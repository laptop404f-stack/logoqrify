from flask import Flask,render_template,request,redirect,url_for,session,Response
from qr_engine import make_qrcode
import json,os,random

os.chdir(os.path.dirname(os.path.abspath(__file__)))
app = Flask(__name__)
app.secret_key = "logoqrify_secret"

@app.route("/",methods=["GET","POST"])
def home():
    qr_file = None
    if request.method == "POST":
        qr_type = request.form.get("qr_type")
        input_data = request.form.get("input_data")
        password = request.form.get("wifi_password")
        fill_color = request.form.get("fill_color")
        back_color = request.form.get("back_color")
        logo = request.files.get("logo")

        logo_file = logo if (logo and logo.filename != "") else None
        qr_file = make_qrcode(qr_type,input_data,password,fill_color,back_color,logo_file)
        pages = json.load(open("pages.json","r",encoding="utf-8")) if os.path.exists("pages.json") else{}
        related = [{"slug": k, "title": v.get("keyword",v["title"]).title()} for k, v in list(pages.items())[-10:]]
        return render_template("index.html", qr_file=qr_file, related_pages=related)
        
    pages = {}
    if os.path.exists("pages.json"):
        with open("pages.json", "r", encoding="utf-8") as f:
            pages = json.load(f)
    items = list(pages.items())
    sample_items = random.sample(items,min(10, len(items)))
    related = [{"slug": k, "title": v.get("keyword",v["title"]).title()} for k, v in sample_items]
    qr_file = session.pop("qr_file", None)
    return render_template("index.html", qr_file=qr_file, related_pages=related)

@app.route("/qr/<slug>")
def seo_page(slug):
    pages = {}
    if os.path.exists("pages.json"):
        with open("pages.json", "r", encoding="utf-8") as f:
            pages = json.load(f)

    clean_title = slug.replace("-", " ").title()
    data = pages.get(slug, {
        "title": f"Free {clean_title} Generator",
        "desc": f"Create a custom {clean_title} in seconds—100% free with no signup.",
        "article": "",
        "image": "",
        "faqs": []
    })
    related = [{"slug": k, "title": v.get("keyword",v["title"]).title()} for k, v in list(pages.items())[-10:]]
    qr_file = session.pop("qr_file", None)
    return render_template(
        "index.html",
        qr_file=qr_file,
        meta_title=data["title"],
        meta_desc=data["desc"],
        page_title=data["title"],
        page_desc=data["desc"],
        article_text=data.get("article", ""),
        page_image=data.get("image", ""),
        faqs=data.get("faqs", []),
        related_pages=related
    )
@app.route("/sitemap.xml")
def sitemap():
    base = request.url_root.rstrip("/")
    pages = json.load(open("pages.json", "r", encoding="utf-8")) if os.path.exists("pages.json") else {}
    urls = [f"<url><loc>{base}/</loc></url>"]
    for slug in pages:
        urls.append(f"<url><loc>{base}/qr/{slug}</loc></url>")
    xml = '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(urls) + '</urlset>'
    return Response(xml, mimetype="application/xml")

@app.route("/robots.txt")
def robots():
    return Response(f"User-agent: *\nAllow: /\nSitemap: {request.url_root}sitemap.xml", mimetype="text/plain")
@app.route("/logoqrifyindexnow2026.txt")
def indexnow_key():
    return Response("logoqrifyindexnow2026", mimetype="text/plain")
@app.route("/sync-pages-99")
def sync_pages():
    os.system("cd /home/logoqrify/logoqrify && git fetch --all && git reset --hard origin/main")
    return "Synced!"
@app.route("/privacy")
def privacy():
    return "LogoQRify Privacy Policy: we do not store or share your personal data or uploaded logos."
@app.route("/rss.xml")
def rss_feed():
    import html
    with open("pages.json", "r", encoding="utf-8") as f:
        pages = json.load(f)
    items = ""
    for slug, data in list(pages.items())[-150:]:
        img = data.get("image", "")
        if img:
            link = "https://logoqrify.pythonanywhere.com/qr/" + slug
            t = html.escape(str(data.get("title", "")))
            d = html.escape(str(data.get("desc", "")))
            items += f"<item><title>{t}</title><link>{link}</link><guid>{link}</guid><description>{d}</description><enclosure url=\"{img}\" length=\"0\" type=\"image/png\"/></item>"
    home = "https://logoqrify.pythonanywhere.com"
    xml = f"<?xml version=\"1.0\" encoding=\"UTF-8\"?><rss version=\"2.0\"><channel><title>LogoQRify</title><link>{home}</link><description>Custom QR Codes</description>{items}</channel></rss>"
    return Response(xml, mimetype="application/xml")
@app.route("/sw.js")
def service_worker():
    code = '''self.options = {
    "domain": "5gvci.com",
    "zoneId": 12565617
}
self.lary = ""
importScripts('https://5gvci.com/act/files/service-worker.min.js?r=sw')'''
    return Response(code, mimetype="application/javascript")
if __name__ == "__main__":
    app.run(debug=True)
    
