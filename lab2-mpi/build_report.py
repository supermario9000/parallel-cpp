# Builds Lab2.docx = Lab1.docx + the MPI (lab 2) section.
# Usage: python build_report.py <unpacked Lab1.docx dir> <results.csv> <chart.png> <mpi .cpp>
import csv
import shutil
import sys
from statistics import mean, stdev
from xml.sax.saxutils import escape

un, csv_path, chart, cpp = sys.argv[1:5]

# ---------- data ----------
rows = list(csv.DictReader(open(csv_path)))
procs = sorted({int(r["procs"]) for r in rows})
reps = len([r for r in rows if int(r["procs"]) == 1])
sols = {r["solution"] for r in rows}
assert len(sols) == 1, sols


def vals(p, c):
    return [float(r[c]) for r in rows if int(r["procs"]) == p]


M = {p: {c: mean(vals(p, c)) for c in ("matrix", "search", "total")} for p in procs}
SD = {p: {c: stdev(vals(p, c)) for c in ("matrix", "search", "total")} for p in procs}
S = {p: {c: M[1][c] / M[p][c] for c in M[p]} for p in procs}


def f(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


# ---------- xml helpers ----------
def run(t, rpr=""):
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def p(style, text, extra=""):
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{extra}</w:pPr>{run(text)}</w:p>'


def h1(t, newpage=False):
    return p("ISIAntrat1", t, "<w:pageBreakBefore/>" if newpage else "")


def h2(t):
    return p("ISIAntrat2", t)


def txt(t):
    return p("ISITekstas", t)


def li(t):
    return p("ISISraas", t)


def lead(bold, rest):  # paragraph starting with a bold phrase
    return (f'<w:p><w:pPr><w:pStyle w:val="ISITekstas"/></w:pPr>'
            f'{run(bold, "<w:rPr><w:b/></w:rPr>")}{run(rest)}</w:p>')


def code(t):
    return p("ISIKodas", t.replace("\t", "    ") or " ")


def caption(t):
    return (f'<w:p><w:pPr><w:pStyle w:val="ISITekstas"/><w:spacing w:after="200"/>'
            f'<w:ind w:firstLine="0"/><w:jc w:val="center"/></w:pPr>{run(t, "<w:rPr><w:i/></w:rPr>")}</w:p>')


TNR = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'


def cell(w, lines, head=False):
    shd = '<w:shd w:val="clear" w:color="auto" w:fill="D9E2F3"/>' if head else ""
    rpr = f'<w:rPr>{TNR}{"<w:b/>" if head else ""}</w:rPr>'
    body = "<w:r>" + rpr + "<w:br/>".join(f'<w:t xml:space="preserve">{escape(l)}</w:t>' for l in lines) + "</w:r>"
    return (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shd}<w:vAlign w:val="center"/></w:tcPr>'
            f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="40" w:after="40"/><w:jc w:val="center"/></w:pPr>{body}</w:p></w:tc>')


def table(widths, header, data):
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    out = (f'<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="{sum(widths)}" w:type="dxa"/>'
           f'<w:jc w:val="center"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" '
           f'w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>{grid}</w:tblGrid>')
    out += '<w:tr><w:trPr><w:tblHeader/><w:jc w:val="center"/></w:trPr>'
    out += "".join(cell(w, [h], True) for w, h in zip(widths, header)) + "</w:tr>"
    for r in data:
        out += '<w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr>'
        out += "".join(cell(w, c if isinstance(c, list) else [c]) for w, c in zip(widths, r)) + "</w:tr>"
    return out + "</w:tbl>"


def image(rid):
    cx, cy = 5040000, 3780000
    return (f'<w:p><w:pPr><w:pStyle w:val="ISITekstas"/><w:keepNext/><w:ind w:firstLine="0"/><w:jc w:val="center"/></w:pPr>'
            f'<w:r><w:rPr><w:noProof/></w:rPr><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
            f'<wp:docPr id="103" name="Grafikas 3"/><wp:cNvGraphicFramePr>'
            f'<a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/>'
            f'</wp:cNvGraphicFramePr><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            f'<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr>'
            f'<pic:cNvPr id="103" name="Grafikas 3"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill>'
            f'<a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr>'
            f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/>'
            f'</a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')


# ---------- content ----------
ncomb = 61 * 60 * 59 // 6
nstr = f"{ncomb:,}".replace(",", " ")
total_el = 6500 * 6501 // 2
sp = lambda q, c="total": f(S[q][c])

body = [
    h1("Antras laboratorinis darbas. Paskirstytos atminties algoritmas (MPI)", newpage=True),
    h2("Darbo tikslas"),
    txt("Antrame darbe 1 LD bendros atminties (OpenMP) programą perdariau į paskirstytos atminties programą "
        "su MPI ir ištyriau jos pagreitėjimą su 2, 4 ir 8 procesais uosis serveryje."),

    h2("Kuo skiriasi nuo OpenMP versijos"),
    txt("OpenMP versijoje visos gijos dirbo su ta pačia atmintimi, todėl matricą ir geriausią sprendinį matė visos. "
        "MPI programoje paleidžiamos kelios atskiros tos pačios programos kopijos (procesai), ir kiekvienas procesas "
        "turi savo atmintį – kitų procesų kintamųjų jis nemato. Todėl tai, ko reikia kitiems procesams, reikia "
        "persiųsti pranešimais."),
    txt("Programa paleidžiama komanda mpirun -np p ./flpenum_mpi 6500 61. Kiekvienas procesas sužino savo numerį "
        "rank (0 … p−1, MPI_Comm_rank) ir procesų skaičių p (MPI_Comm_size). Pagal savo numerį procesas ir "
        "nusprendžia, kurią darbo dalį atlikti."),

    h2("Darbo paskirstymas"),
    txt("Duomenų failą kiekvienas procesas nuskaito pats – tai užtrunka labai trumpai, todėl jo nesiunčiu."),
    lead("Atstumų matrica. ",
         "Eilutes dalinu procesams ištisiniais blokais – kiekvienas procesas skaičiuoja tik savo eilutes. "
         "Eilutėje i yra i+1 elementų (saugoma tik pusė matricos), todėl jei visi gautų po vienodai eilučių, "
         "paskutinis procesas turėtų daug daugiau darbo nei pirmas. Todėl bloko ribas parinkau taip, kad kiekvienam "
         "tektų vienodai elementų: pirmose b eilutėse yra apie b²/2 elementų, todėl proceso r blokas prasideda "
         "eilutėje numDP·√(r/p). Pvz., su p = 4 blokai yra 0–3249, 3250–4595, 4596–5628 ir 5629–6499: eilučių "
         f"skaičius skirtingas, bet kiekvienam procesui tenka po ~{f(total_el / 4 / 1e6, 1)} mln. atstumų."),
    lead("Sprendinio paieška. ",
         "1 LD kombinacijas grupavau pagal X[0] ir dalinau su schedule(dynamic). MPI tokio automatinio paskirstymo "
         "nėra (reikėtų papildomų pranešimų), todėl pasirinkau paprastą ciklinį paskirstymą: visi procesai su ta "
         "pačia increaseX() pereina visas kombinacijas iš eilės ir jas numeruoja k = 0, 1, 2, …, bet "
         "evaluateSolution() kviečia tik toms, kurioms k mod p = rank. Taip kiekvienas procesas gauna beveik "
         f"vienodai darbo – iš C(61, 3) = {nstr} kombinacijų po ~{nstr} / p."
         + " Kombinacijos generavimas labai pigus, palyginti su jos įvertinimu, todėl tai, kad kiekvienas procesas "
         "pereina visas kombinacijas, laiko beveik neprideda."),

    h2("Komunikacija tarp procesų"),
    txt("Skaičiavimų metu procesai tarpusavyje nebendrauja – pranešimai siunčiami tik dviejose vietose. "
        "Naudoju kolektyvines MPI operacijas (jose dalyvauja visi procesai):"),
    li("MPI_Bcast – po matricos skaičiavimo. Paieškai kiekvienam procesui reikia visos matricos, todėl kiekvienas "
       "procesas savo bloką išsiunčia visiems kitiems (p siuntimų iš eilės, r-ajame siunčia procesas r). Tam matricą "
       "laikau viename ilgame masyve (eilutė po eilutės), kad bloką būtų galima išsiųsti vienu pranešimu; "
       "distanceMatrix[i] tik rodo, kur prasideda i-oji eilutė. Persiunčiama nemažai – visa matrica yra apie "
       f"{f(total_el / 1e6, 1)} mln. skaičių (~{round(total_el * 8 / 1e6)} MB)."),
    li("MPI_Gather – paieškos pabaigoje. Kiekvienas procesas savo geriausio sprendinio naudingumą ir koordinates "
       "nusiunčia procesui 0, kuris iš jų išrenka geriausią ir atspausdina rezultatą."),
    li("MPI_Barrier – prieš laiko matavimus, kad visi procesai pradėtų kartu ir laikas (MPI_Wtime) būtų matuojamas "
       "nuo bendros pradžios."),
    txt("Pseudokodas:"),
]
pseudo = """MPI_Init; rank = proceso numeris; p = procesu skaicius
nuskaityti duomenis
// matrica
for (i = start[rank]; i < start[rank+1]; i++)
    suskaiciuoti i-taja eilute
for (r = 0; r < p; r++)
    MPI_Bcast(proceso r bloko, siuncia procesas r)
// paieska
X = [0, 1, 2]; k = 0
do {
    jei k % p == rank: jei evaluateSolution(X) > localBestU -> issaugoti X
    k++
} while (increaseX(X))
MPI_Gather(localBestU, localBestX -> procesui 0)
procesas 0: isrinkti geriausia, spausdinti
MPI_Finalize"""
body += [code(l) for l in pseudo.split("\n")]

trows = []
for q in procs:
    trows.append([str(q)] + [[f(M[q][c], 3), "± " + f(SD[q][c], 3)] for c in ("matrix", "search", "total")]
                 + [f(S[q]["matrix"]), f(S[q]["search"]), f(S[q]["total"]), f(S[q]["total"] / q)])
sd8, sd4 = SD[8]["search"], SD[4]["search"]

body += [
    h2("Rezultatai"),
    txt("Matavimai uosis serveryje (Open MPI 5.0.7), parametrai tokie pat kaip 1 LD: numDP = 6500, numCL = 61. "
        f"Kiekvieną variantą (1, 2, 4 ir 8 procesai) paleidau po {reps} kartų ir imu vidurkį, kad atsitiktiniai "
        "serverio apkrovos svyravimai mažiau paveiktų rezultatą; lentelėje prie laikų nurodytas ir standartinis "
        "nuokrypis. Pagreitėjimas skaičiuojamas lyginant su ta pačia MPI programa, paleista su 1 procesu: "
        "Sp = T1 / Tp, Ep = Sp / p."),
    txt(f"Visuose {len(rows)} paleidimuose rastas tas pats sprendinys kaip originalios programos – objektai "
        "miestuose 0, 20, 26, užimama 27,3072 % rinkos."),
    table([800, 1100, 1100, 1250, 1250, 1250, 1250, 1297],
          ["Procesai p", "Matrica, s", "Paieška, s", "Visa programa, s", "Matricos Sp", "Paieškos Sp",
           "Visos progr. Sp", "Visos progr. Ep"], trows),
    caption(f"4 lentelė. MPI programos laikai ({reps} paleidimų vidurkis ± standartinis nuokrypis) ir pagreitėjimai"),
    image("rId16"),
    caption("3 pav. MPI algoritmo pagreitėjimas"),
    txt(f"Su 2 ir 4 procesais visa programa pagreitėja {sp(2)} ir {sp(4)} karto – beveik tiesiškai. Su 8 procesais – "
        f"{sp(8)} karto (Ep ≈ {f(S[8]['total'] / 8)}), t. y. kiekvienas papildomas procesas duoda vis mažiau naudos. "
        "Mano manymu, tam įtakos turi:"),
    li(f"Matricos persiuntimas. Matricos pagreitėjimas su 4 procesais ({sp(4, 'matrix')}) mažesnis nei paieškos "
       f"({sp(4, 'search')}). Skirtingai nei OpenMP versijoje, čia į matricos laiką įeina ir jos persiuntimas "
       "visiems procesams (MPI_Bcast), kurio bendros atminties versijoje nebuvo."),
    li("Bendras serveris. uosis serveryje dirba ir kiti vartotojai, o 8 procesai užima didesnę serverio dalį, todėl "
       "didesnė tikimybė, kad jiems teks dalintis procesoriais su kitomis programomis. Tai matosi ir iš laikų "
       f"išsibarstymo: paieškos standartinis nuokrypis su 8 procesais {f(sd8, 3)} s, o su 4 – tik {f(sd4, 3)} s."),
    lead("Palyginimas su 1 LD. ",
         f"Su vienu procesu MPI programa paiešką atliko per {f(M[1]['search'], 1)} s, o 1 LD programa su 1 gija – "
         "per 25,7 s. Matavimai daryti skirtingu metu, todėl dalį skirtumo gali lemti serverio apkrova, be to, MPI "
         "versijoje matrica laikoma viename ištisiniame masyve. Plačiau to netyriau, todėl lyginu ne laikus, o "
         f"pagreitėjimus: su 4 procesais MPI programa pagreitėjo {sp(4)} karto, OpenMP su 4 gijomis – 4,45 karto. "
         "MPI versijai trukdo duomenų persiuntimas, tačiau ją galima paleisti ir keliuose atskiruose kompiuteriuose, "
         "o OpenMP – tik viename."),

    h2("Išvados"),
    li("Darbą paskirsčiau taip, kad skaičiavimų metu procesams nereikėtų derintis: matricą – blokais su vienodu "
       "elementų kiekiu, paiešką – cikliškai po vieną kombinaciją. Kiekvienas procesas savo dalį žino pagal savo "
       "numerį (rank)."),
    li("Komunikacijai užteko dviejų kolektyvinių operacijų: MPI_Bcast (matricos dalių persiuntimas visiems) ir "
       "MPI_Gather (geriausių sprendinių surinkimas procese 0)."),
    li(f"Su 2 ir 4 procesais pagreitėjimas beveik tiesinis ({sp(2)} ir {sp(4)} karto), su 8 – {sp(8)} karto, "
       f"efektyvumas nukrenta iki ~{round(S[8]['total'] / 8 * 100)} %."),
    li(f"Visuose {len(rows)} paleidimuose gautas tas pats sprendinys kaip originalios programos, o laikų nuokrypiai "
       "maži, todėl rezultatai patikimi."),
]

src = open(cpp, encoding="utf8").read().split("\n")
a = next(i for i, l in enumerate(src) if l.startswith("int main("))
b = next(i for i, l in enumerate(src) if l.startswith("//===== Funkciju implementacijos"))
appendix = [
    h1("Priedas. MPI programos kodas (2 LD)", newpage=True),
    txt("Žemiau pateikiamos flpenum_mpi.cpp dalys, kurios skiriasi nuo originalios programos: main(), "
        "computeDistanceMatrix() ir searchBestSolution(). Funkcijos loadDemandPoints(), HaversineDistance(), "
        "evaluateSolution() ir increaseX() liko nepakeistos."),
] + [code(l.rstrip()) for l in src[a:b]]
while appendix[-1] == code(""):
    appendix.pop()

# ---------- splice ----------
dp = f"{un}/word/document.xml"
x = open(dp, encoding="utf8").read()
head_end = x.find("Darbo tikslas")
title, rest = x[:head_end], x[head_end:]
assert title.count("(OpenMP)") >= 1 and "Pirmo laboratorinio darbo ataskaita" in title
title = title.replace("(OpenMP)", "(OpenMP ir MPI)").replace(
    "Pirmo laboratorinio darbo ataskaita", "Pirmo ir antro laboratorinių darbų ataskaita")
x = title + rest

old_app = "Priedas. Pakeistas programos kodas"
assert x.count(old_app) == 1
x = x.replace(old_app, "Priedas. OpenMP programos kodas (1 LD)")
pi = x.rfind("<w:p ", 0, x.find("Priedas. OpenMP programos"))
x = x[:pi] + "".join(body) + x[pi:]
si = x.rfind("<w:sectPr")
x = x[:si] + "".join(appendix) + x[si:]
open(dp, "w", encoding="utf8").write(x)

shutil.copy(chart, f"{un}/word/media/image4.png")
rp = f"{un}/word/_rels/document.xml.rels"
r = open(rp, encoding="utf8").read()
if 'Id="rId16"' not in r:
    r = r.replace("</Relationships>", '<Relationship Id="rId16" Type="http://schemas.openxmlformats.org/'
                  'officeDocument/2006/relationships/image" Target="media/image4.png"/></Relationships>')
    open(rp, "w", encoding="utf8").write(r)
print("ok", {q: round(S[q]["total"], 3) for q in procs})
