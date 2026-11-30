"""MySQL persistence and admin authentication for Google Maps Scraper Kit.

Connects to the MySQL server configured in .env (MYSQL_HOST, MYSQL_PORT, MYSQL_USER,
MYSQL_PASSWORD, MYSQL_DATABASE), creates the schema automatically on startup, stores
all scraped jobs and leads, and manages admin users and sessions.

If MySQL is unreachable (e.g. before custom/remote credentials are added to .env),
the engine continues running with local SQLite/CSV storage and HMAC-signed admin
sessions, reporting the MySQL status in the dashboard so you can reconnect anytime.
"""
import hashlib
import hmac
import json
import os
import re
import secrets
import threading
import time
from datetime import datetime, timedelta, timezone

try:
    import pymysql
    import pymysql.cursors
except ImportError:  # pragma: no cover - optional if pymysql is not installed
    pymysql = None


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_dotenv(path=None):
    """Load key=value pairs from .env into os.environ without overwriting existing vars."""
    env_path = path or os.path.join(ROOT, ".env")
    if not os.path.isfile(env_path):
        return
    with open(env_path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k and k not in os.environ:
                os.environ[k] = v


def _hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"pbkdf2_sha256${salt}${dk.hex()}"


def _verify_password(password, stored):
    try:
        alg, salt, digest = stored.split("$", 2)
        if alg != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
        return hmac.compare_digest(dk.hex(), digest)
    except Exception:
        return False


class MySQLBridge:
    """Thread-safe MySQL store for admin users/sessions, scrape jobs, and scraped leads."""

    def __init__(self, env_path=None):
        load_dotenv(env_path)
        self.lock = threading.RLock()
        self.connected = False
        self.last_error = ""
        self._secret = (os.environ.get("ADMIN_SECRET") or "").strip() or secrets.token_hex(32)
        self._fallback_sessions = {}
        self.host = os.environ.get("MYSQL_HOST", "127.0.0.1").strip() or "127.0.0.1"
        try:
            self.port = int(os.environ.get("MYSQL_PORT", "3306") or "3306")
        except ValueError:
            self.port = 3306
        self.user = os.environ.get("MYSQL_USER", "root").strip() or "root"
        self.password = os.environ.get("MYSQL_PASSWORD", "")
        self.database = os.environ.get("MYSQL_DATABASE", "gmaps_scraper").strip() or "gmaps_scraper"
        self.admin_login_enabled = os.environ.get("ADMIN_LOGIN", "1").strip() not in ("0", "false", "False", "no")
        self.admin_user = os.environ.get("ADMIN_USERNAME", "admin").strip() or "admin"
        self.admin_password = os.environ.get("ADMIN_PASSWORD", "admin123") or "admin123"
        self.connect()

    def reload_env_and_connect(self, env_path=None):
        """Re-read .env (overwriting MYSQL_* / ADMIN_*) and reconnect."""
        p = env_path or os.path.join(ROOT, ".env")
        if os.path.isfile(p):
            with open(p, encoding="utf-8", errors="replace") as f:
                for raw in f:
                    line = raw.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, _, v = line.partition("=")
                    k = k.strip()
                    v = v.strip().strip('"').strip("'")
                    if k:
                        os.environ[k] = v
        self.host = os.environ.get("MYSQL_HOST", "127.0.0.1").strip() or "127.0.0.1"
        try:
            self.port = int(os.environ.get("MYSQL_PORT", "3306") or "3306")
        except ValueError:
            self.port = 3306
        self.user = os.environ.get("MYSQL_USER", "root").strip() or "root"
        self.password = os.environ.get("MYSQL_PASSWORD", "")
        self.database = os.environ.get("MYSQL_DATABASE", "gmaps_scraper").strip() or "gmaps_scraper"
        return self.connect()

    def _conn(self, with_db=True):
        if pymysql is None:
            raise RuntimeError("pymysql is not installed")
        kw = dict(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            charset="utf8mb4",
            connect_timeout=4,
            read_timeout=10,
            write_timeout=10,
            autocommit=True,
            cursorclass=pymysql.cursors.DictCursor,
        )
        if with_db:
            kw["database"] = self.database
        return pymysql.connect(**kw)

    def connect(self):
        """Connect to MySQL, ensure database & tables exist, and seed default admin."""
        with self.lock:
            if pymysql is None:
                self.connected = False
                self.last_error = "pymysql package not installed"
                return False
            try:
                safe_db = re.sub(r"[^A-Za-z0-9_]", "_", self.database)
                self.database = safe_db
                c0 = self._conn(with_db=False)
                try:
                    with c0.cursor() as cur:
                        cur.execute(
                            f"CREATE DATABASE IF NOT EXISTS `{safe_db}` "
                            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                        )
                finally:
                    c0.close()
                c = self._conn(with_db=True)
                try:
                    with c.cursor() as cur:
                        cur.execute(
                            """
                            CREATE TABLE IF NOT EXISTS admin_users (
                                id INT AUTO_INCREMENT PRIMARY KEY,
                                username VARCHAR(120) NOT NULL UNIQUE,
                                password_hash VARCHAR(255) NOT NULL,
                                role VARCHAR(32) NOT NULL DEFAULT 'admin',
                                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
                            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                            """
                        )
                        cur.execute(
                            """
                            CREATE TABLE IF NOT EXISTS admin_sessions (
                                token VARCHAR(128) PRIMARY KEY,
                                username VARCHAR(120) NOT NULL,
                                expires_at DATETIME NOT NULL,
                                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                INDEX idx_expires (expires_at)
                            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                            """
                        )
                        cur.execute(
                            """
                            CREATE TABLE IF NOT EXISTS jobs (
                                id VARCHAR(64) PRIMARY KEY,
                                name VARCHAR(255) NOT NULL,
                                date VARCHAR(64) NOT NULL,
                                status VARCHAR(32) NOT NULL,
                                data LONGTEXT NOT NULL,
                                error TEXT NOT NULL,
                                progress LONGTEXT NOT NULL,
                                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                            """
                        )
                        cur.execute(
                            """
                            CREATE TABLE IF NOT EXISTS leads (
                                id BIGINT AUTO_INCREMENT PRIMARY KEY,
                                job_id VARCHAR(64) NOT NULL,
                                data_id VARCHAR(191) NOT NULL DEFAULT '',
                                place_id VARCHAR(191) NOT NULL DEFAULT '',
                                title VARCHAR(255) NOT NULL DEFAULT '',
                                category VARCHAR(255) NOT NULL DEFAULT '',
                                categories VARCHAR(512) NOT NULL DEFAULT '',
                                business_status VARCHAR(128) NOT NULL DEFAULT '',
                                phone VARCHAR(64) NOT NULL DEFAULT '',
                                whatsapp VARCHAR(64) NOT NULL DEFAULT '',
                                emails VARCHAR(512) NOT NULL DEFAULT '',
                                website VARCHAR(512) NOT NULL DEFAULT '',
                                address VARCHAR(512) NOT NULL DEFAULT '',
                                review_rating VARCHAR(16) NOT NULL DEFAULT '',
                                review_count VARCHAR(32) NOT NULL DEFAULT '',
                                instagram VARCHAR(512) NOT NULL DEFAULT '',
                                facebook VARCHAR(512) NOT NULL DEFAULT '',
                                linkedin VARCHAR(512) NOT NULL DEFAULT '',
                                tiktok VARCHAR(512) NOT NULL DEFAULT '',
                                youtube VARCHAR(512) NOT NULL DEFAULT '',
                                x VARCHAR(512) NOT NULL DEFAULT '',
                                ig_followers VARCHAR(32) NOT NULL DEFAULT '',
                                ig_bio VARCHAR(512) NOT NULL DEFAULT '',
                                fb_followers VARCHAR(32) NOT NULL DEFAULT '',
                                fb_bio VARCHAR(512) NOT NULL DEFAULT '',
                                li_followers VARCHAR(32) NOT NULL DEFAULT '',
                                li_industry VARCHAR(128) NOT NULL DEFAULT '',
                                li_bio VARCHAR(512) NOT NULL DEFAULT '',
                                latitude VARCHAR(32) NOT NULL DEFAULT '',
                                longitude VARCHAR(32) NOT NULL DEFAULT '',
                                raw_json LONGTEXT NOT NULL,
                                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                INDEX idx_job_id (job_id),
                                INDEX idx_title (title(120)),
                                UNIQUE KEY uniq_job_place (job_id, data_id(128))
                            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                            """
                        )
                        for col_def in (
                            ("categories", "VARCHAR(512) NOT NULL DEFAULT ''"),
                            ("business_status", "VARCHAR(128) NOT NULL DEFAULT ''"),
                            ("ig_followers", "VARCHAR(32) NOT NULL DEFAULT ''"),
                            ("ig_bio", "VARCHAR(512) NOT NULL DEFAULT ''"),
                            ("fb_followers", "VARCHAR(32) NOT NULL DEFAULT ''"),
                            ("fb_bio", "VARCHAR(512) NOT NULL DEFAULT ''"),
                            ("li_followers", "VARCHAR(32) NOT NULL DEFAULT ''"),
                            ("li_industry", "VARCHAR(128) NOT NULL DEFAULT ''"),
                            ("li_bio", "VARCHAR(512) NOT NULL DEFAULT ''"),
                        ):
                            try:
                                cur.execute(f"ALTER TABLE leads ADD COLUMN {col_def[0]} {col_def[1]}")
                            except Exception:
                                pass
                        cur.execute("SELECT COUNT(*) AS cnt FROM admin_users")
                        if cur.fetchone()["cnt"] == 0:
                            cur.execute(
                                "INSERT INTO admin_users (username, password_hash, role) VALUES (%s, %s, 'admin')",
                                (self.admin_user, _hash_password(self.admin_password)),
                            )
                finally:
                    c.close()
                self.connected = True
                self.last_error = ""
                return True
            except Exception as e:
                self.connected = False
                self.last_error = f"{type(e).__name__}: {e}"
                return False

    def status(self):
        return {
            "connected": self.connected,
            "host": self.host,
            "port": self.port,
            "database": self.database,
            "user": self.user,
            "error": self.last_error,
        }

    # ── Admin authentication ──

    def verify_admin(self, username, password):
        username = (username or "").strip()
        if not username or not password:
            return False
        if self.connected:
            try:
                c = self._conn()
                try:
                    with c.cursor() as cur:
                        cur.execute("SELECT password_hash FROM admin_users WHERE username = %s", (username,))
                        row = cur.fetchone()
                        if row and _verify_password(password, row["password_hash"]):
                            return True
                finally:
                    c.close()
            except Exception:
                pass
        return hmac.compare_digest(username, self.admin_user) and hmac.compare_digest(password, self.admin_password)

    def create_session(self, username, ttl_hours=24):
        token = secrets.token_urlsafe(32)
        exp = datetime.now(timezone.utc) + timedelta(hours=ttl_hours)
        self._fallback_sessions[token] = (username, exp.timestamp())
        if self.connected:
            try:
                c = self._conn()
                try:
                    with c.cursor() as cur:
                        cur.execute(
                            "INSERT INTO admin_sessions (token, username, expires_at) VALUES (%s, %s, %s)",
                            (token, username, exp.strftime("%Y-%m-%d %H:%M:%S")),
                        )
                finally:
                    c.close()
            except Exception:
                pass
        return token

    def verify_session(self, token):
        if not token:
            return None
        rec = self._fallback_sessions.get(token)
        if rec:
            if rec[1] > time.time():
                return rec[0]
            self._fallback_sessions.pop(token, None)
        if self.connected:
            try:
                c = self._conn()
                try:
                    with c.cursor() as cur:
                        cur.execute(
                            "SELECT username, expires_at FROM admin_sessions WHERE token = %s",
                            (token,),
                        )
                        row = cur.fetchone()
                        if row:
                            exp = row["expires_at"]
                            if isinstance(exp, datetime):
                                exp_ts = exp.replace(tzinfo=timezone.utc).timestamp()
                            else:
                                exp_ts = time.time() + 60
                            if exp_ts > time.time():
                                self._fallback_sessions[token] = (row["username"], exp_ts)
                                return row["username"]
                            cur.execute("DELETE FROM admin_sessions WHERE token = %s", (token,))
                finally:
                    c.close()
            except Exception:
                pass
        return None

    def delete_session(self, token):
        if not token:
            return
        self._fallback_sessions.pop(token, None)
        if self.connected:
            try:
                c = self._conn()
                try:
                    with c.cursor() as cur:
                        cur.execute("DELETE FROM admin_sessions WHERE token = %s", (token,))
                finally:
                    c.close()
            except Exception:
                pass

    # ── Job & lead persistence ──

    def sync_job(self, job):
        if not self.connected or not job:
            return
        try:
            c = self._conn()
            try:
                with c.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO jobs (id, name, date, status, data, error, progress)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        ON DUPLICATE KEY UPDATE
                            name = VALUES(name),
                            status = VALUES(status),
                            data = VALUES(data),
                            error = VALUES(error),
                            progress = VALUES(progress)
                        """,
                        (
                            job["ID"],
                            str(job.get("Name") or "")[:255],
                            str(job.get("Date") or "")[:64],
                            str(job.get("Status") or "")[:32],
                            json.dumps(job.get("Data") or {}),
                            str(job.get("Error") or ""),
                            json.dumps(job.get("Progress") or {}),
                        ),
                    )
            finally:
                c.close()
        except Exception as e:
            self.last_error = f"{type(e).__name__}: {e}"

    def sync_leads(self, jid, rows):
        if not self.connected or not rows:
            return
        try:
            c = self._conn()
            try:
                with c.cursor() as cur:
                    sql = """
                        INSERT INTO leads (
                            job_id, data_id, place_id, title, category, categories, business_status, phone, whatsapp, emails, website,
                            address, review_rating, review_count, instagram, facebook, linkedin, tiktok,
                            youtube, x, ig_followers, ig_bio, fb_followers, fb_bio, li_followers, li_industry, li_bio,
                            latitude, longitude, raw_json
                        ) VALUES (
                            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s, %s, %s, %s, %s,
                            %s, %s, %s
                        )
                        ON DUPLICATE KEY UPDATE
                            place_id = VALUES(place_id),
                            title = VALUES(title),
                            category = VALUES(category),
                            categories = VALUES(categories),
                            business_status = VALUES(business_status),
                            phone = VALUES(phone),
                            whatsapp = VALUES(whatsapp),
                            emails = VALUES(emails),
                            website = VALUES(website),
                            address = VALUES(address),
                            review_rating = VALUES(review_rating),
                            review_count = VALUES(review_count),
                            instagram = VALUES(instagram),
                            facebook = VALUES(facebook),
                            linkedin = VALUES(linkedin),
                            tiktok = VALUES(tiktok),
                            youtube = VALUES(youtube),
                            x = VALUES(x),
                            ig_followers = VALUES(ig_followers),
                            ig_bio = VALUES(ig_bio),
                            fb_followers = VALUES(fb_followers),
                            fb_bio = VALUES(fb_bio),
                            li_followers = VALUES(li_followers),
                            li_industry = VALUES(li_industry),
                            li_bio = VALUES(li_bio),
                            latitude = VALUES(latitude),
                            longitude = VALUES(longitude),
                            raw_json = VALUES(raw_json)
                    """
                    vals = []
                    for i, r in enumerate(rows):
                        did = str(r.get("data_id") or r.get("place_id") or f"{r.get('title','')}|{r.get('address','')}|{i}")[:191]
                        vals.append((
                            jid,
                            did,
                            str(r.get("place_id") or "")[:191],
                            str(r.get("title") or "")[:255],
                            str(r.get("category") or "")[:255],
                            str(r.get("categories") or "")[:512],
                            str(r.get("status") or "")[:128],
                            str(r.get("phone") or "")[:64],
                            str(r.get("whatsapp") or "")[:64],
                            str(r.get("emails") or "")[:512],
                            str(r.get("website") or "")[:512],
                            str(r.get("address") or "")[:512],
                            str(r.get("review_rating") or "")[:16],
                            str(r.get("review_count") or "")[:32],
                            str(r.get("instagram") or "")[:512],
                            str(r.get("facebook") or "")[:512],
                            str(r.get("linkedin") or "")[:512],
                            str(r.get("tiktok") or "")[:512],
                            str(r.get("youtube") or "")[:512],
                            str(r.get("x") or "")[:512],
                            str(r.get("ig_followers") or "")[:32],
                            str(r.get("ig_bio") or "")[:512],
                            str(r.get("fb_followers") or "")[:32],
                            str(r.get("fb_bio") or "")[:512],
                            str(r.get("li_followers") or "")[:32],
                            str(r.get("li_industry") or "")[:128],
                            str(r.get("li_bio") or "")[:512],
                            str(r.get("latitude") or "")[:32],
                            str(r.get("longitude") or "")[:32],
                            json.dumps(r, ensure_ascii=False),
                        ))
                    cur.executemany(sql, vals)
            finally:
                c.close()
        except Exception as e:
            self.last_error = f"{type(e).__name__}: {e}"

    def delete_job(self, jid):
        if not self.connected:
            return
        try:
            c = self._conn()
            try:
                with c.cursor() as cur:
                    cur.execute("DELETE FROM leads WHERE job_id = %s", (jid,))
                    cur.execute("DELETE FROM jobs WHERE id = %s", (jid,))
            finally:
                c.close()
        except Exception as e:
            self.last_error = f"{type(e).__name__}: {e}"

    def query_leads(self, search="", job_id="", has_phone=False, has_whatsapp=False, has_email=False,
                    status_filter="all", category="", limit=100, offset=0):
        if not self.connected:
            return None
        where = ["1=1"]
        args = []
        if job_id:
            where.append("job_id = %s")
            args.append(job_id)
        if search:
            like = f"%{search}%"
            where.append("(title LIKE %s OR category LIKE %s OR categories LIKE %s OR address LIKE %s OR phone LIKE %s OR whatsapp LIKE %s OR emails LIKE %s)")
            args.extend([like, like, like, like, like, like, like])
        if has_phone:
            where.append("phone <> ''")
        if has_whatsapp:
            where.append("whatsapp <> ''")
        if has_email:
            where.append("emails <> ''")
        if status_filter == "active":
            where.append("LOWER(business_status) NOT LIKE %s AND LOWER(business_status) NOT LIKE %s")
            args.extend(["%permanently closed%", "%temporarily closed%"])
        elif status_filter == "closed":
            where.append("(LOWER(business_status) LIKE %s OR LOWER(business_status) LIKE %s)")
            args.extend(["%permanently closed%", "%temporarily closed%"])
        if category:
            cat_terms = [t.strip() for t in category.split(",") if t.strip()]
            if cat_terms:
                or_parts = []
                for t in cat_terms:
                    or_parts.append("(category LIKE %s OR categories LIKE %s)")
                    args.extend([f"%{t}%", f"%{t}%"])
                where.append("(" + " OR ".join(or_parts) + ")")
        clause = " AND ".join(where)
        c = self._conn()
        try:
            with c.cursor() as cur:
                cur.execute(f"SELECT COUNT(*) AS total FROM leads WHERE {clause}", args)
                total = cur.fetchone()["total"]
                cur.execute(
                    f"""
                    SELECT id, job_id, title, category, categories, business_status, phone, whatsapp, emails, website, address,
                           review_rating, review_count, instagram, facebook, linkedin, tiktok, youtube, x,
                           ig_followers, ig_bio, fb_followers, fb_bio, li_followers, li_industry, li_bio, created_at
                    FROM leads
                    WHERE {clause}
                    ORDER BY id DESC
                    LIMIT %s OFFSET %s
                    """,
                    args + [int(limit), int(offset)],
                )
                items = cur.fetchall()
                for it in items:
                    if isinstance(it.get("created_at"), datetime):
                        it["created_at"] = it["created_at"].isoformat()
                return {"total": total, "items": items, "source": "mysql"}
        finally:
            c.close()

    def stats(self):
        if not self.connected:
            return None
        try:
            c = self._conn()
            try:
                with c.cursor() as cur:
                    cur.execute(
                        """
                        SELECT
                            COUNT(*) AS total_leads,
                            SUM(phone <> '') AS with_phone,
                            SUM(whatsapp <> '') AS with_whatsapp,
                            SUM(emails <> '') AS with_email
                        FROM leads
                        """
                    )
                    r = cur.fetchone() or {}
                    cur.execute("SELECT COUNT(*) AS total_jobs FROM jobs")
                    j = cur.fetchone() or {}
                    return {
                        "total_leads": int(r.get("total_leads") or 0),
                        "with_phone": int(r.get("with_phone") or 0),
                        "with_whatsapp": int(r.get("with_whatsapp") or 0),
                        "with_email": int(r.get("with_email") or 0),
                        "total_jobs": int(j.get("total_jobs") or 0),
                        "source": "mysql",
                    }
            finally:
                c.close()
        except Exception:
            return None
