#!/usr/bin/env python3
"""يضيف ترجمة إنجليزية (حقل en) لبيانات site/data.json الحالية. للاستخدام مرة واحدة."""
import json
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "site" / "data.json"
d = json.loads(P.read_text(encoding="utf-8"))

C = {  # competitors
"fleetoo": dict(
 strengths=["One platform: tracking, maintenance, fuel, inspection, rental and telecom","Issue and renew the operating card from the same platform","30-minute demo and a lot of Arabic content (blog and webinars)","Varied devices: plug-in OBD with no technician, heat-resistant devices, an asset tracker"],
 why="Same audience as ours (rental and logistics) and it ties compliance to the product, and its digital marketing is stronger than ours. It is the closest competitor in concept.",
 tgaNote="Says it holds a Wasl license. I did not find its name in the published lists.",
 gov="Wasl, Tam, Qiwa, ZATCA, Logisti (per its website)",
 price="Not published. Priced by tier: 1-49, 50-200, 201-500, over 500 vehicles.",
 scale="Claims more than 15,000 vehicles and 30% operating savings, and scales up to 5,000 vehicles for a single client.",
 links=["Home","Why Fleetoo","Wasl guide"]),
"afaqy": dict(
 strengths=["Older than most competitors, with a strong government presence","Large client base that handles fleets of a thousand vehicles and more","Wasl linkage in compliance reports (claim)"],
 why="Strongest in government and enterprise contracts. Its published weaknesses (English-first interface, products on separate accounts, slow sales) come from a competitor's blog, so treat them with caution. Our opening is small fleets that its long sales cycle does not reach.",
 tgaNote="A similar name (Afaqy / Afaqi) appears in the 2019 TGA release. Make sure it is the same company.",
 gov="Ministry of Hajj and the school bus program (from a secondary post)",
 price="Quote only.",
 scale="Riyadh, since 2005. Claims 320 thousand devices and 3,500 clients (secondary source, from a competitor).",
 links=["IOTee (comparison)","2019 list"]),
"tracking": dict(
 strengths=["Approved \"Made in Saudi\" devices with a smart power mode that lasts days to months","AI assistant (Fleeti), failure prediction, driver behavior scoring and idle cost","RFID card that blocks unauthorized refueling or starting","Installation that respects the vehicle warranty, and ERP and HR integration"],
 why="Combines accreditation, a platform and named clients, and is in our own city. It shows the ability to target very large fleets.",
 tgaNote="Its legal name (Al-Hulul Al-Mubarrada) is on the 2026 list on the Trkify site, a secondary source.",
 gov="Wasl (client testimonial). It did not name the TGA in text.",
 price="A device with TGA linkage at 650 SAR in a marketplace ad. No platform prices published.",
 scale="Jeddah. 6 registered patents. Clients in rental, schools and contracting. Proposes a contract to Lumi (34 thousand vehicles).",
 links=["Website","Lumi proposal"]),
"zain": dict(
 strengths=["First operator with a national fleet system for businesses","Data hosted inside the Kingdom","Network and enterprise sales teams"],
 why="Its ability to sell to large enterprises through telecom contracts makes it a risk for large fleets, not small ones.",
 tgaNote="Not mentioned in the sources. Licensed as a telecom operator.",
 gov="Not mentioned.",
 price="Not published.",
 scale="Launched in April 2024. Devices built and assembled locally, and data on Zain Cloud. Partnership with Pioneers Systems for IoT. (Announcement dated 17 April 2024; I found no client figures.)",
 links=["Zain announcement"]),
"elm": dict(
 strengths=["Controls the compliance channel itself","Government and major partnerships","Public investment"],
 why="We do not compete with it on government linkage. It matters for government and large fleets, and the product is part of its portfolio, not its first specialty.",
 tgaNote="It developed the Wasl platform that the TGA requires, and is not an ordinary provider. The name \"Al-Ilm for Information Security\" appeared in a secondary list.",
 gov="Wasl (operator), Ministry of Transport, SDAIA (per a secondary comparison)",
 price="Not public.",
 scale="Partnership with Petromin (October 2024) for digital fleet solutions.",
 links=["Petromin partnership"]),
"tawasol": dict(
 strengths=["Qualified by the TGA since the mandate began","An SFDA registration may mean temperature and cold-chain monitoring solutions (not verified)"],
 why="Long-standing accredited providers hold a mandatory client base of trucks. Its threat depends on its number of clients, which I do not know.",
 tgaNote="\"Tawasol Riyadh Company\" is in the 2019 TGA release.",
 gov="Wasl (from the qualification list). Listed in the SFDA register dated 20/04/2026, without details of the field.",
 price="Not published.",
 scale="I could not open its website and do not know its size.",
 links=["Website","SFDA register"]),
"zard": dict(
 strengths=["AI cameras with ADAS and DMS over 4G streaming","180 days of trip history","Arabic and English support and a ready device store"],
 why="Stronger in cameras and devices than in compliance. It competes directly for small fleets with published prices. The lack of TGA accreditation limits it.",
 tgaNote="Mentions a CST (telecom regulator) license. Does not mention the TGA.",
 gov="Not mentioned. Mentions municipalities as a use case.",
 price="An OBD device (R56L) at about 257 SAR and a Fleet package at 12,000 SAR (duration not stated) through the BSTA store. V6/V7/V8 cameras listed.",
 scale="Fleets from 5 to 5,000 vehicles. A case study of a distributor with more than 40 vans.",
 links=["Solutions","BSTA store"]),
"fit": dict(
 strengths=["Teltonika devices with a cloud platform","A simple solution for small and medium fleets (Mobiliz)","AI driver safety monitoring"],
 why="Strong in the Eastern Province, and competes for the small and medium segment we target.",
 tgaNote="I found no mention.",gov="Not mentioned.",price="Not published.",
 scale="Al Khobar, with offices in Bahrain, Jordan and the UAE. Uses Teltonika devices and resells Mobiliz.",
 links=["Website"]),
"tektronix": dict(
 strengths=["School bus cameras with RFID and parent notification","360° cameras for heavy vehicles and MDVR","ADAS and DMS camera in one device, and fuel tank and temperature sensors"],
 why="Specializes in cameras and school transport and covers many sectors (ambulance, ports, waste). It threatens us if our clients are camera-fleet operators.",
 tgaNote="No accreditation mentioned. Only mentions \"certified technicians\".",gov="Not mentioned.",
 price="Quote only: reply within 24 hours and a proposal within 48 hours.",
 scale="Coverage of 13 regions and installation in 20 cities (claim). The order form starts from 1-10 vehicles.",
 links=["Solutions"]),
"fleetplus": dict(
 strengths=["A declared network of more than 5,000 fuel stations and service providers","Daily fuel limits and abnormal consumption alerts","Maintenance scheduling by kilometer and date, and a driver app in four languages","Setup within 48 hours"],
 why="Targets small fleets with fuel and maintenance without heavy GPS tracking. It competes in the same segment we want.",
 tgaNote="No accreditation mentioned.",gov="No linkage. Exports reports for audits and tenders.",
 price="Not published. Free analysis and a savings calculator.",
 scale="Starts from 5 vehicles. Claims about 30% savings and subscription payback in 90 days.",
 links=["Page"]),
"sts": dict(
 strengths=["Tracking devices of its own manufacture","Predictive maintenance and driver behavior algorithms","Temperature sensors and RFID"],
 why="I see no named clients and no accreditation, so its threat is low for now.",
 tgaNote="No accreditation mentioned.",gov="Not mentioned.",price="Not published.",
 scale="An unnamed case of a 700-truck fleet across several cities (saved 20% fuel and cut breakdowns 30%, a claim).",
 links=["Page"]),
"wialon": dict(
 strengths=["Data inside the Kingdom (Wialon Hosting and Lite)","Ready Wasl forwarding with no programming by the partner","Thousands of device models supported","Wialon Local stays available for private hosting"],
 why="It lowers the entry barrier: any small provider can now offer Wasl-compliant tracking quickly. Expect new competitors at low prices. It is also a possible supplier for us.",
 tgaNote="A software platform, not a tracking company. Works through partners.",
 gov="Built-in direct forwarding to Wasl (new).",price="Through partners.",
 scale="More than 40 local partner companies and more than 100,000 vehicles in the Kingdom, and its connected vehicles grew more than 50% in 2025 (per its announcement, TahawulTech 3 September 2026).",
 newNote="Saudi data center on 6 August 2026",
 links=["Announcement","TahawulTech"]),
"saphyroo": dict(
 strengths=["Proof of delivery with photos and location","Fatigue and phone-use detection inside the cab","Maintenance inspection with photos"],
 why="New with no visible accreditation, so no near-term threat. Watch whether it gets Wasl.",
 tgaNote="Neither Wasl nor the TGA is mentioned.",gov="Not mentioned.",price="Not published.",
 scale="Australian. Saudi site and remote setup. No named clients.",
 newNote="Expanded to Saudi Arabia in February 2026",
 links=["News item"]),
"iotee": dict(
 strengths=["Bilingual app: GPS, fuel, cameras and maintenance"],
 why="No Saudi client base. It publishes comparisons that rank itself first, so it is a biased source.",
 tgaNote="Says its data is \"Wasl-ready\". No accreditation.",gov="Reports for TGA reviews (claim).",
 price="Per vehicle with no minimum. No figures.",
 scale="10 to 500+ vehicles. Admits it does not serve clients in Saudi Arabia yet.",
 links=["Its comparison"]),
"mobily": dict(
 strengths=["An SME package aimed at small fleets competes in our segment","Deployment on Mobily Cloud or on premises, with API integration","GSM or satellite connectivity (Pro SAT)","Arabic and English interface and 24/7 support"],
 why="Its sales channel through existing telecom contracts gives it ready access to medium and large fleets, and the SME package comes close to our segment. The lack of published prices and clients limits my ability to measure its real activity.",
 tgaNote="The page mentions \"registering the client on the Wasl platform\" as part of the service. It does not mention the TGA or a license number.",
 gov="Wasl (client registration). Targets government, public transport and education.",
 price="Five packages: Essential, Pro, Pro+, Pro SAT and SME. No published prices. Ordering via 901 with a commercial registration and a VAT certificate.",
 scale="No published client or vehicle figures.",
 links=["Service page"]),
"stc": dict(
 strengths=["Lists a \"fleet control service\" under business IoT solutions (from the site menu only)"],
 why="A large operator with an enterprise presence, but I did not read its product details. I rated it medium until the page can be read. The agent can complete this on update.",
 tgaNote="I could not read the service page (an error page appeared). No information on accreditation.",
 gov="Unknown.",price="Not published.",scale="No figures.",
 links=["Service page"]),
"safee": dict(
 strengths=["AI cameras (fatigue, phone, smoking and lane departure detection)","More than 50 alert types by email, SMS and WhatsApp","Temperature and humidity monitoring and warehouse management"],
 why="Strong in content and cameras and reaches Gulf markets, but its Saudi presence is not documented with clients. I watch it more than I fear it.",
 tgaNote="Says it works to the TGA requirements, registers buses and fleets in Wasl and keeps data on servers inside the Kingdom (Khaleej Times, January 2024, no license number).",
 gov="Wasl (claim).",price="Not published.",
 scale="Based in Dubai. No client names or fleet sizes mentioned.",
 links=["Khaleej Times article","Its blog"]),
"eagleiot": dict(
 strengths=["Teltonika and Queclink devices and Howen cameras","Cold chain, generator and ATM monitoring solutions","Installation, integration and consulting services"],
 why="No visible accreditation and no named clients, so its threat is low for now.",
 tgaNote="Does not claim Wasl. Its page only advises the client to check regulatory approvals.",
 gov="Not mentioned.",price="Not published. Demo on request.",scale="No figures and no named clients.",
 links=["Page"]),
}
for c in d["competitors"]:
    t = C[c["id"]]
    en = {k: v for k, v in t.items() if k not in ("links",)}
    en["links"] = t["links"]
    c["en"] = en

K = {  # clients: name, sector, gov, note, newNote, linkLabel
"lumi": dict(name="Lumi Rental",sector="Car rental",note="Fleet of 33,250 vehicles at the end of 2023. Tracking prepared a proposal for it with a 12-week plan, and there is no evidence of a contract. It currently uses Teltonika devices.",link="Tracking proposal"),
"moktashef": dict(name="Al-Moktashef Schools Group",sector="School transport",note="Three international schools in Jeddah. A case study on the Tracking site. The size is an estimate from the number of schools.",link="Tracking site"),
"key": dict(name="Key Rent a Car",sector="Car rental",note="Testimonial from the IT manager. Size not published, though it bought 100 Audi cars in one batch (January 2025). The estimate is based on its branch network.",link="Audi news"),
"seder": dict(name="Seder Group",sector="Not specified",gov="Wasl",note="Testimonial from the commercial manager mentioning Wasl linkage and warranty-respecting installation. It may be Seder for contracting and trade, please verify.",link="Tracking site"),
"mampco": dict(name="Musaed Al-Mutairi (MAMPCO)",sector="Operations and assets",note="Testimonial from an operations supervisor. Size not published.",link="Tracking site"),
"wesam": dict(name="Wesam Al-Khaleej",sector="Not specified",note="Listed as a client with no testimonial.",link="Tracking site"),
"jumaih": dict(name="Enterprise Al-Jumaih Car Rental",sector="Car rental",note="Its rental operations manager writes on the Fleetoo blog. This does not prove a contract.",link="Fleetoo site"),
"rafed": dict(name="Tatweer Transportation Services (Rafed)",sector="School transport",gov="Ministry of Education",note="More than 13,000 buses and vehicles. Partner of the Ministry of Education for school transport. Its sensors run on an AVL system and the provider is not named.",link="August 2024 news"),
"hajj": dict(name="Ministry of Hajj and Umrah",sector="Government",gov="Ministry of Hajj and Umrah",note="A claim from a competitor's comparison (IOTee). No direct source.",link="Comparison"),
"moe": dict(name="Ministry of Education, school bus program",sector="Government school transport",gov="Ministry of Education",note="A claim from a competitor's comparison (IOTee). May overlap with Rafed above.",link="Comparison"),
"petromin": dict(name="Petromin",sector="Automotive and services",note="A partnership announced with Elm in October 2024 for digital fleet solutions. Size not published.",link="News item"),
"budget": dict(name="Budget Saudi",sector="Car rental",note="Fleet exceeded 50,000 vehicles, and it targets 60,000 by the end of 2025 (CEO figures, company numbers). The tracking provider is unknown.",newNote="Added 1 December 2026",link="Figures"),
}
for c in d["clients"]:
    t = K[c["id"]]
    c["en"] = {k: v for k, v in t.items()}

U = {
"رؤيه (rooya.ai)":("Rooya (rooya.ai)","Mentioned as a driver behavior analytics platform. Not confirmed."),
"مسافة (masafh.net)":("Masafah (masafh.net)","Mentioned as a tracking and cameras platform. Not confirmed."),
"تراكينق ماب (trackingmaps.sa)":("TrackingMaps (trackingmaps.sa)","Its page title is \"avl-tracking-maps\". I did not read its content."),
"Maknoon":("Maknoon","Riyadh, since 2014, Arabic interface, 50-500 vehicles (competitor's claim)."),
"Mowafrit":("Mowafrit","Jeddah, logistics and last mile (competitor's claim)."),
"Auto Connect":("Auto Connect","Al Khobar, industrial fleets (competitor's claim)."),
"Geotab وSamsara":("Geotab and Samsara","International. Their prices are two to three times the local ones according to a secondary comparison."),
"Teltonika":("Teltonika","A device manufacturer, not a competitor. Used by many companies."),
"الأسطورة الرقمية للأنظمة الحاسب الآلي":("Al-Ostoura Digital for Computer Systems","On a secondary list (Trkify 2026) of TGA-accredited companies. No other information."),
"الركين للاتصالات وتقنية المعلومات":("Al-Rakeen Communications and IT","On the same secondary list. No other information."),
"اكسبريس لتقنية المعلومات":("Express IT","On the same secondary list. No other information."),
"تطور العالمية لتقنية المعلومات":("Tatweer Global IT","On the same secondary list (mentioned twice). No other information."),
"هدير الآلات للمقاولات":("Hadeer Al-Alat Contracting","On the same secondary list. No other information."),
"الطريق الآمن لتكنولوجيا المعلومات":("Al-Tariq Al-Aman IT","On the same secondary list. No other information."),
"أنظمة التتبع لتقنية المعلومات":("Tracking Systems for IT","On the same secondary list (a one-person company). No other information."),
}
for u in d["unverified"]:
    n, t = U[u["n"]]; u["en"] = {"n": n, "d": t}

N = {
"n-wialon-2026-08":("Wialon launches in-Kingdom hosting with built-in Wasl forwarding","More than 40 local providers use it for more than 100,000 vehicles. It lowers the entry barrier for new competitors."),
"n-tga-committees-2026-09":("The TGA forms five committees for land transport violations","For three years, covering taxis, delivery and land transport. Violations mentioned include not installing an approved tracking device or not linking it to Wasl. The source is a tracking vendor, and I found no official statement on fines."),
"n-wasl-rules-2026-09":("Wasl connection and in-Kingdom hosting of tracking data are mandatory","Not transmitting data stops shipping documents (Bayan) and blocks issuing or renewing the operating card, with fines and vehicle impoundment according to the article."),
}
for n in d["news"]:
    t, s = N[n["id"]]; n["en"] = {"title": t, "summary": s}

# سجل التحديثات
e = d["changelog"][0]
e["summary_en"] = "First expanded update: 4 new competitors, a new client, 3 news items, and updates to Wialon and Zain."
R = {"mobily":"Service page mentions Wasl registration and five packages including SME","stc":"A fleet service under IoT (page could not be read)","safee":"Khaleej Times article mentions Wasl and local servers","eagleiot":"A tracking platform from Power Orbit",
     "wialon":"Figures and data from the August 2026 announcement","zain":"Confirmed the announcement date","budget":"Fleet of more than 50,000 vehicles","7 شركات":"Names of accredited companies on a 2026 secondary list"}
for c in e["changes"]:
    c["reason_en"] = R[c["id"]]

# عناوين المصادر
SRC = {
"Lumi (عرض Tracking)":"Lumi (Tracking proposal)","Argaam: أسطول لومي 2023":"Argaam: Lumi fleet 2023",
"عاجل: قائمة هيئة النقل 2019":"Ajel: TGA list 2019","عاجل: رافد والنقل المدرسي":"Ajel: Rafed and school transport",
"Saudi Gazette: علم وبترومين":"Saudi Gazette: Elm and Petromin","IOTee: مقارنة (مصدر متحيز)":"IOTee: comparison (biased source)",
"trkify: شركات التتبع 2026":"Trkify: tracking companies 2026",
"تهاوُل تك: قواعد النقل وأين تعيش بيانات الأسطول (3 سبتمبر 2026)":"TahawulTech: transport rules and where fleet data lives (3 September 2026)",
"trkify: خمس لجان لمخالفات النقل البري (4 سبتمبر 2026، مصدر تسويقي)":"Trkify: five land transport violation committees (4 September 2026, marketing source)",
"Argaam: بدجت السعودية":"Argaam: Budget Saudi",
}
for s in d["sources"]:
    if len(s) == 2 and s[0] in SRC: s.append(SRC[s[0]])

# تسميات الروابط داخل العملاء والمنافسين
for c in d["competitors"]:
    c["links"] = [l[:2] + [c["en"]["links"][i]] for i, l in enumerate(c["links"])]
    del c["en"]["links"]
for c in d["clients"]:
    if c.get("link"):
        c["link"] = c["link"][:2] + [c["en"].pop("link")]
    else:
        c["en"].pop("link", None)
P.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", len(d["competitors"]), len(d["clients"]))
