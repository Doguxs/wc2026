"""
2026 FIFA Dünya Kupası - Kişisel Takip Sitesi
-----------------------------------------------
Flask ile yazılmış, eğlenceli bir giriş ekranı (Ronaldo/Messi sorusu),
geçmiş maç sonuçları, gelecek maçlar ve basit istatistikler içeren site.
"""

from flask import Flask, render_template, redirect, url_for, session, request, flash
from datetime import datetime
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "worldcup.db")

app = Flask(__name__)
app.secret_key = "bu-anahtari-degistir-lutfen"  # Canlıya alırken mutlaka değiştir!


# ---------------------------------------------------------------------------
# VERİTABANI
# ---------------------------------------------------------------------------
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stage TEXT NOT NULL,
            home_team TEXT NOT NULL,
            away_team TEXT NOT NULL,
            home_score INTEGER,
            away_score INTEGER,
            match_date TEXT NOT NULL,
            venue TEXT,
            summary TEXT,
            status TEXT NOT NULL DEFAULT 'upcoming'  -- 'played' | 'upcoming'
        )
    """)
    conn.commit()

    # Eğer tablo boşsa örnek/gerçek verilerle doldur
    count = c.execute("SELECT COUNT(*) FROM matches").fetchone()[0]
    if count == 0:
        seed_matches(conn)
    conn.close()


def seed_matches(conn):
    """2026 Dünya Kupası'ndan gerçek sonuçlar (oynanan) ve bilinen fikstür (yaklaşan)."""
    played = [
        ("Round of 32", "Canada", "South Africa", 1, 0, "2026-06-28", "Toronto",
         "Kanada, ev sahibi avantajını kullanarak turu geçti."),
        ("Round of 32", "Brazil", "Japan", 2, 1, "2026-06-29", "Houston",
         "Brezilya, Japonya karşısında zorlanarak da olsa 16'lı tura yükseldi."),
        ("Round of 32", "Germany", "Paraguay", 1, 1, "2026-06-29", "Miami",
         "Uzatmalarda skor değişmedi, Paraguay penaltılarda 4-3 kazandı."),
        ("Round of 32", "Netherlands", "Morocco", 1, 1, "2026-06-29", "Los Angeles",
         "Fas, penaltılarda 3-2 üstünlük kurarak sürpriz yaptı."),
        ("Round of 32", "Norway", "Ivory Coast", 2, 1, "2026-06-30", "New York",
         "Norveç, son dakikalarda bulduğu golle turu geçti."),
        ("Round of 32", "France", "Sweden", 3, 0, "2026-06-30", "New York",
         "Fransa rahat bir galibiyetle çeyrek finale adını yazdırdı."),
        ("Round of 32", "Mexico", "Ecuador", 2, 0, "2026-06-30", "Guadalajara",
         "Ev sahibi Meksika, taraftarı önünde farklı kazandı."),
        ("Round of 32", "England", "DR Congo", 2, 1, "2026-07-01", "Houston",
         "İngiltere zorlu bir maçın ardından turu geçmeyi başardı."),
        ("Round of 32", "Belgium", "Senegal", 3, 2, "2026-07-01", "Toronto",
         "Uzatmalara sarkan maçta Belçika kazanan taraf oldu."),
        ("Round of 32", "USA", "Bosnia and Herzegovina", 2, 0, "2026-07-01", "Los Angeles",
         "Ev sahibi ABD, güçlü bir performansla 16'lı tura yükseldi."),
        ("Round of 32", "Spain", "Austria", 3, 0, "2026-07-02", "Los Angeles",
         "İspanya, etkileyici oyunuyla farklı kazandı."),
        ("Round of 32", "Portugal", "Croatia", 2, 1, "2026-07-02", "Vancouver",
         "Portekiz, Hırvatistan'ı geriden gelerek eledi."),
        ("Round of 32", "Switzerland", "Algeria", 2, 0, "2026-07-02", "Vancouver",
         "İsviçre, disiplinli oyunuyla turu rahat geçti."),
        ("Round of 32", "Egypt", "Australia", 1, 1, "2026-07-03", "Atlanta",
         "Mısır, penaltılarda 4-2 üstünlük kurarak çeyrek finale yükseldi."),
        ("Round of 32", "Argentina", "Cape Verde", 3, 2, "2026-07-03", "Atlanta",
         "Arjantin, sürpriz yapan Cape Verde'yi zorlanarak geçti."),
        ("Round of 32", "Colombia", "Ghana", 1, 0, "2026-07-03", "Toronto",
         "Kolombiya, tek golle turu geçmeyi başardı."),
        ("Round of 16", "Morocco", "Canada", 3, 0, "2026-07-04", "Boston",
         "Fas, ev sahibi Kanada'yı farklı skorla eleyerek çeyrek finale yükseldi."),
        ("Round of 16", "France", "Paraguay", 1, 0, "2026-07-04", "Philadelphia",
         "Fransa, zorlu bir sınavdan tek golle geçti."),
    ]

    upcoming = [
        ("Round of 16", "Brazil", "Norway", None, None, "2026-07-05", "East Rutherford", None),
        ("Round of 16", "Mexico", "England", None, None, "2026-07-05", "Mexico City", None),
        ("Round of 16", "Spain", "Portugal", None, None, "2026-07-06", "Dallas", None),
        ("Round of 16", "Belgium", "USA", None, None, "2026-07-06", "Seattle", None),
        ("Round of 16", "Egypt", "Argentina", None, None, "2026-07-07", "Atlanta", None),
        ("Round of 16", "Switzerland", "Colombia", None, None, "2026-07-07", "Vancouver", None),
        ("Quarter-final", "Morocco", "France", None, None, "2026-07-09", "Boston", None),
        ("Final", "TBD", "TBD", None, None, "2026-07-19", "East Rutherford", None),
    ]

    c = conn.cursor()
    for stage, home, away, hs, as_, date, venue, summary in played:
        c.execute("""INSERT INTO matches
            (stage, home_team, away_team, home_score, away_score, match_date, venue, summary, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'played')""",
            (stage, home, away, hs, as_, date, venue, summary))

    for stage, home, away, hs, as_, date, venue, summary in upcoming:
        c.execute("""INSERT INTO matches
            (stage, home_team, away_team, home_score, away_score, match_date, venue, summary, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'upcoming')""",
            (stage, home, away, hs, as_, date, venue, summary))
    conn.commit()


# ---------------------------------------------------------------------------
# GİRİŞ KAPISI (RONALDO / MESSİ)
# ---------------------------------------------------------------------------
def login_required(view_func):
    from functools import wraps

    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not session.get("dogru_giris"):
            return redirect(url_for("gate"))
        return view_func(*args, **kwargs)
    return wrapped


@app.route("/", methods=["GET", "POST"])
def gate():
    # Zaten doğru cevap verdiyse direkt ana sayfaya yönlendir
    if session.get("dogru_giris"):
        return redirect(url_for("home"))

    if request.method == "POST":
        secim = request.form.get("secim")
        if secim == "ronaldo":
            session["dogru_giris"] = True
            return redirect(url_for("home"))
        else:
            # Messi seçildiyse: hata mesajı göster ve siteden at (session temizle)
            session.clear()
            return render_template("gate.html", hata=True)

    return render_template("gate.html", hata=False)


@app.route("/cikis")
def cikis():
    session.clear()
    return redirect(url_for("gate"))


# ---------------------------------------------------------------------------
# SAYFALAR
# ---------------------------------------------------------------------------
@app.route("/anasayfa")
@login_required
def home():
    conn = get_db()
    yaklasan = conn.execute(
        "SELECT * FROM matches WHERE status='upcoming' ORDER BY match_date ASC LIMIT 5"
    ).fetchall()
    son_sonuclar = conn.execute(
        "SELECT * FROM matches WHERE status='played' ORDER BY match_date DESC LIMIT 5"
    ).fetchall()
    conn.close()
    return render_template("index.html", yaklasan=yaklasan, son_sonuclar=son_sonuclar)


@app.route("/maclar")
@login_required
def maclar():
    conn = get_db()
    filtre = request.args.get("durum", "hepsi")
    if filtre == "oynanan":
        veriler = conn.execute(
            "SELECT * FROM matches WHERE status='played' ORDER BY match_date DESC"
        ).fetchall()
    elif filtre == "yaklasan":
        veriler = conn.execute(
            "SELECT * FROM matches WHERE status='upcoming' ORDER BY match_date ASC"
        ).fetchall()
    else:
        veriler = conn.execute(
            "SELECT * FROM matches ORDER BY match_date ASC"
        ).fetchall()
    conn.close()
    return render_template("matches.html", maclar=veriler, filtre=filtre)


@app.route("/istatistikler")
@login_required
def istatistikler():
    conn = get_db()
    oynanan = conn.execute("SELECT * FROM matches WHERE status='played'").fetchall()
    conn.close()

    toplam_mac = len(oynanan)
    toplam_gol = sum((m["home_score"] or 0) + (m["away_score"] or 0) for m in oynanan)
    ortalama_gol = round(toplam_gol / toplam_mac, 2) if toplam_mac else 0

    gol_sayaci = {}
    for m in oynanan:
        gol_sayaci[m["home_team"]] = gol_sayaci.get(m["home_team"], 0) + (m["home_score"] or 0)
        gol_sayaci[m["away_team"]] = gol_sayaci.get(m["away_team"], 0) + (m["away_score"] or 0)
    en_golcu_5 = sorted(gol_sayaci.items(), key=lambda x: x[1], reverse=True)[:5]

    return render_template(
        "stats.html",
        toplam_mac=toplam_mac,
        toplam_gol=toplam_gol,
        ortalama_gol=ortalama_gol,
        en_golcu_5=en_golcu_5,
    )


@app.route("/mac/<int:mac_id>")
@login_required
def mac_detay(mac_id):
    conn = get_db()
    mac = conn.execute("SELECT * FROM matches WHERE id=?", (mac_id,)).fetchone()
    conn.close()
    if mac is None:
        return redirect(url_for("maclar"))
    return render_template("match_detail.html", mac=mac)


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)