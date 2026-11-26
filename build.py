#!/usr/bin/env python3
# LoanNest static site generator — pure stdlib.
import json, os, shutil, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
SITE_NAME = "LoanNest"
SITE_URL = "https://loannest.pages.dev"
INDEXNOW_KEY = "9a4f3b2c1d8e7f6a5b4c3d2e1f0a9b8c"
YEAR = 2026

with open(os.path.join(ROOT, "data", "states.json"), encoding="utf-8") as f:
    STATES = json.load(f)

def money0(n): return "$" + format(round(n), ",")

def header():
    return """<header><div class="wrap">
<a class="logo" href="./">Loan<span>Nest</span></a>
<nav>
<a href="mortgage-calculator">Mortgage</a>
<a href="auto-loan-calculator">Auto</a>
<a href="credit-card-payoff-calculator">Credit Card</a>
<a href="compound-interest-calculator">Compound Interest</a>
</nav></div></header>"""

def footer():
    return """<footer><div class="wrap">
<p>LoanNest — free US loan &amp; mortgage calculators. Estimates for planning only; not financial advice.
Property tax rates are approximate statewide averages.</p>
<p>Sister site: <a href="https://paychecknest.pages.dev/">PaycheckNest — take-home pay calculators</a></p>
<p>&copy; %d LoanNest</p></div></footer>""" % datetime.date.today().year

def page(title, desc, path, body):
    canonical = SITE_URL + ("/" if path == "index.html" else "/" + path[:-5])
    return """<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:type" content="website">
<link rel="stylesheet" href="assets/style.css">
</head><body>
%s
<main class="wrap">
%s
</main>
%s
</body></html>""" % (title, desc, canonical, title, desc, header(), body, footer())

def state_links(current=None, suffix="mortgage-calculator"):
    out = ['<div class="state-links">']
    for s in STATES:
        if s["slug"] == current: continue
        out.append('<a href="%s-%s">%s</a>' % (s["slug"], suffix, s["abbr"]))
    out.append('</div>')
    return "".join(out)

# ---------- state mortgage page ----------
def state_mortgage_page(st):
    name, slug, ptax = st["name"], st["slug"], st["ptax"]
    title = "%s Mortgage Calculator %d — Monthly Payment with Taxes" % (name, YEAR)
    desc = "Free %s mortgage calculator with %.2f%%%% average property tax, insurance and PMI. See your real monthly payment, total interest and amortization schedule." % (name, ptax)

    # example at $400k, 20% down, 6.5%, 30y
    r_ex = 6.5 / 100 / 12
    n = 360
    f = (1 + r_ex) ** n
    pi_ex = 320000 * r_ex * f / (f - 1)
    tax_ex = 400000 * ptax / 100 / 12

    body = """
<div class="hero">
<h1>%(name)s Mortgage Calculator %(year)d</h1>
<p>Your real monthly payment in %(name)s: principal &amp; interest + %(ptax).2f%%%% average property tax + homeowners insurance + PMI.</p>
</div>

<div class="card">
<div class="row">
<div><label for="price">Home price ($)</label><input id="price" type="number" value="400000" min="0" step="5000"></div>
<div><label for="down">Down payment (%%)</label><input id="down" type="number" value="20" min="0" max="90" step="1"></div>
</div>
<div class="row">
<div><label for="rate">Interest rate (%%)</label><input id="rate" type="number" value="6.5" min="0" max="20" step="0.05"></div>
<div><label for="years">Loan term (years)</label><select id="years">
<option value="30">30-year fixed</option><option value="15">15-year fixed</option><option value="20">20-year fixed</option></select></div>
</div>
<div class="row">
<div><label for="ptax">Property tax rate (%% — %(abbr)s avg %(ptax).2f%%%%)</label><input id="ptax" type="number" value="%(ptax)s" min="0" max="5" step="0.01"></div>
<div><label for="ins">Home insurance ($/year)</label><input id="ins" type="number" value="1800" min="0" step="50"></div>
</div>
<button class="btn" id="calc-btn">Calculate Payment</button>

<div class="results" id="results">
<p style="margin-top:8px">Estimated total monthly payment</p>
<div class="big" id="r-total"></div>
<table>
<tr><th>Monthly breakdown</th><th class="num">Amount</th></tr>
<tr><td>Principal &amp; interest</td><td class="num" id="r-pi"></td></tr>
<tr><td>Property tax</td><td class="num" id="r-tax"></td></tr>
<tr><td>Home insurance</td><td class="num" id="r-ins"></td></tr>
<tr><td>PMI (down &lt; 20%%)</td><td class="num" id="r-pmi"></td></tr>
</table>
<table>
<tr><th>Loan totals</th><th class="num">Amount</th></tr>
<tr><td>Down payment</td><td class="num" id="r-down"></td></tr>
<tr><td>Loan amount</td><td class="num" id="r-principal"></td></tr>
<tr><td>Total interest over life</td><td class="num" id="r-interest"></td></tr>
<tr><td>All-in cost (loan+tax+ins+PMI)</td><td class="num" id="r-cost"></td></tr>
</table>
<h3 style="margin-top:16px">Balance by year</h3>
<table><tr><th>Year</th><th class="num">Remaining balance</th></tr><tbody id="r-sched"></tbody></table>
</div>
</div>

<div class="card content">
<h2>Buying a home in %(name)s</h2>
<p>The average effective property tax rate in %(name)s is about <strong>%(ptax).2f%%</strong> of home value per year.
On a $400,000 home with 20%% down at 6.5%% for 30 years, that's roughly <strong>%(pi)s/month</strong> for principal and interest,
plus <strong>%(tax)s/month</strong> in property taxes.</p>
<h2>Tips for %(name)s homebuyers</h2>
<ul>
<li>Put 20%% down to avoid PMI — it typically costs 0.3%%–1%% of the loan per year</li>
<li>A 15-year term raises the monthly payment but can save six figures of interest</li>
<li>Property taxes vary by county and city — adjust the rate above for your area</li>
<li>One extra payment a year can cut years off your loan — try the <a href="extra-payment-calculator">extra payment calculator</a></li>
</ul>
</div>

<h2 class="section">Mortgage calculators for other states</h2>
%(links)s

<script>window.STATE = %(state_json)s;</script>
<script src="assets/loan.js"></script>
<script src="assets/mortgage-page.js"></script>
""" % {"name": name, "abbr": st["abbr"], "ptax": ptax, "year": YEAR,
       "pi": money0(pi_ex), "tax": money0(tax_ex),
       "links": state_links(slug), "state_json": json.dumps(st)}
    return ("%s-mortgage-calculator.html" % slug, page(title, desc, "%s-mortgage-calculator.html" % slug, body))

# ---------- generic mortgage page (national) ----------
def mortgage_page():
    st = {"slug": "", "name": "US", "abbr": "US", "ptax": 0.99}
    fn, html = state_mortgage_page(st)
    html = html.replace("US Mortgage Calculator", "Mortgage Calculator")
    return ("mortgage-calculator.html",
            page("Mortgage Calculator %d — Monthly Payment, Taxes, Insurance & PMI" % YEAR,
                 "Free mortgage calculator: monthly payment with property tax, insurance and PMI, total interest and full amortization schedule.",
                 "mortgage-calculator.html", html.split('<main class="wrap">')[1].rsplit('</main>', 1)[0]))

# ---------- simple tool pages ----------
def tool_page(filename, title, desc, h1, sub, form_html, js, content_html):
    body = """
<div class="hero"><h1>%s</h1><p>%s</p></div>
<div class="card">%s
<div class="results" id="results"></div>
</div>
<div class="card content">%s</div>
<script src="assets/loan.js"></script>
<script>%s</script>
""" % (h1, sub, form_html, content_html, js)
    return (filename, page(title, desc, filename, body))

def auto_page():
    form = """
<div class="row">
<div><label for="price">Vehicle price ($)</label><input id="price" type="number" value="35000" min="0" step="500"></div>
<div><label for="down">Down payment ($)</label><input id="down" type="number" value="5000" min="0" step="500"></div>
</div>
<div class="row">
<div><label for="rate">APR (%)</label><input id="rate" type="number" value="7" min="0" max="30" step="0.1"></div>
<div><label for="months">Term (months)</label><select id="months">
<option value="60">60 months</option><option value="48">48 months</option><option value="72">72 months</option><option value="36">36 months</option><option value="84">84 months</option></select></div>
</div>
<button class="btn" id="go">Calculate</button>"""
    js = """
document.getElementById("go").addEventListener("click", function(){
  var p=(+document.getElementById("price").value||0)-(+document.getElementById("down").value||0),
      rate=+document.getElementById("rate").value||0, months=+document.getElementById("months").value||60;
  var r=LN.loan({principal:Math.max(0,p), rate:rate, years:months/12});
  document.getElementById("results").innerHTML="<p style='margin-top:8px'>Monthly payment</p><div class='big'>"+LN.money(r.pmt)+"</div>"+
  "<table><tr><th>Item</th><th class='num'>Amount</th></tr>"+
  "<tr><td>Loan amount</td><td class='num'>"+LN.money0(Math.max(0,p))+"</td></tr>"+
  "<tr><td>Total interest</td><td class='num'>"+LN.money0(r.totalInterest)+"</td></tr>"+
  "<tr><td>Total of "+r.months+" payments</td><td class='num'>"+LN.money0(r.total)+"</td></tr></table>";
  document.getElementById("results").classList.add("show");
});"""
    content = """
<h2>Auto loan tips</h2>
<ul>
<li>Shorter terms cost less interest — a 48-month loan saves thousands vs 84 months</li>
<li>Get pre-approved by a credit union before visiting the dealer</li>
<li>Cars depreciate ~20% in year one; a solid down payment keeps you out of negative equity</li>
</ul>"""
    return tool_page("auto-loan-calculator.html",
        "Auto Loan Calculator %d — Car Payment Estimator" % YEAR,
        "Free auto loan calculator: monthly car payment, total interest and cost for any price, down payment, APR and term.",
        "Auto Loan Calculator", "Estimate your monthly car payment in seconds.", form, js, content)

def personal_page():
    form = """
<div class="row">
<div><label for="amount">Loan amount ($)</label><input id="amount" type="number" value="15000" min="0" step="500"></div>
<div><label for="rate">APR (%)</label><input id="rate" type="number" value="11" min="0" max="36" step="0.1"></div>
</div>
<div class="row">
<div><label for="years">Term (years)</label><select id="years">
<option value="3">3 years</option><option value="5">5 years</option><option value="2">2 years</option><option value="7">7 years</option></select></div>
</div>
<button class="btn" id="go">Calculate</button>"""
    js = """
document.getElementById("go").addEventListener("click", function(){
  var p=+document.getElementById("amount").value||0, rate=+document.getElementById("rate").value||0,
      y=+document.getElementById("years").value||3;
  var r=LN.loan({principal:p, rate:rate, years:y});
  document.getElementById("results").innerHTML="<p style='margin-top:8px'>Monthly payment</p><div class='big'>"+LN.money(r.pmt)+"</div>"+
  "<table><tr><th>Item</th><th class='num'>Amount</th></tr>"+
  "<tr><td>Total interest</td><td class='num'>"+LN.money0(r.totalInterest)+"</td></tr>"+
  "<tr><td>Total repaid</td><td class='num'>"+LN.money0(r.total)+"</td></tr></table>";
  document.getElementById("results").classList.add("show");
});"""
    content = """
<h2>Personal loan basics</h2>
<ul>
<li>APRs range from ~7% (excellent credit) to 36% — check your rate before committing</li>
<li>Watch for origination fees (1–8%), which raise the effective APR</li>
<li>Consolidating 25% credit card debt into an 11% personal loan can save thousands</li>
</ul>"""
    return tool_page("personal-loan-calculator.html",
        "Personal Loan Calculator %d — Monthly Payment & Interest" % YEAR,
        "Free personal loan calculator: monthly payment, total interest and total cost by amount, APR and term.",
        "Personal Loan Calculator", "See what a personal loan really costs.", form, js, content)

def cc_page():
    form = """
<div class="row">
<div><label for="balance">Credit card balance ($)</label><input id="balance" type="number" value="8000" min="0" step="100"></div>
<div><label for="apr">APR (%)</label><input id="apr" type="number" value="24" min="0" max="36" step="0.1"></div>
</div>
<div class="row">
<div><label for="pay">Monthly payment ($)</label><input id="pay" type="number" value="300" min="0" step="10"></div>
</div>
<button class="btn" id="go">Calculate Payoff</button>"""
    js = """
document.getElementById("go").addEventListener("click", function(){
  var b=+document.getElementById("balance").value||0, apr=+document.getElementById("apr").value||0,
      pay=+document.getElementById("pay").value||0;
  var r=LN.ccPayoff(b, apr, pay), box=document.getElementById("results");
  if(r.never){ box.innerHTML="<p style='margin-top:8px;color:#c0392b'><b>Payment too low.</b> At this payment you never pay off the balance — it doesn't even cover monthly interest.</p>"; }
  else {
    var years=Math.floor(r.months/12), mo=r.months%12;
    box.innerHTML="<p style='margin-top:8px'>Debt-free in</p><div class='big'>"+r.months+" months</div>"+
    "<p style='color:var(--muted)'>"+(years?years+" years ":"")+mo+" months</p>"+
    "<table><tr><th>Item</th><th class='num'>Amount</th></tr>"+
    "<tr><td>Total interest paid</td><td class='num'>"+LN.money0(r.totalInterest)+"</td></tr>"+
    "<tr><td>Total paid</td><td class='num'>"+LN.money0(r.totalPaid)+"</td></tr></table>";
  }
  box.classList.add("show");
});"""
    content = """
<h2>Escape the minimum-payment trap</h2>
<p>Paying only the minimum on an $8,000 balance at 24% APR keeps you in debt for <strong>decades</strong> and costs more in interest than the original balance. Fixed payments above the minimum change everything:</p>
<ul>
<li>Every extra $50/month typically cuts years off the payoff</li>
<li>Consider a 0% balance-transfer card if your credit qualifies</li>
<li>Avalanche method (highest APR first) saves the most interest</li>
</ul>"""
    return tool_page("credit-card-payoff-calculator.html",
        "Credit Card Payoff Calculator %d — How Long to Pay Off" % YEAR,
        "Free credit card payoff calculator: see how long it takes to become debt-free and how much interest you'll pay at any monthly payment.",
        "Credit Card Payoff Calculator", "Find your debt-free date.", form, js, content)

def compound_page():
    form = """
<div class="row">
<div><label for="principal">Starting amount ($)</label><input id="principal" type="number" value="10000" min="0" step="500"></div>
<div><label for="monthly">Monthly contribution ($)</label><input id="monthly" type="number" value="500" min="0" step="50"></div>
</div>
<div class="row">
<div><label for="rate">Annual return (%)</label><input id="rate" type="number" value="8" min="0" max="30" step="0.5"></div>
<div><label for="years">Years</label><input id="years" type="number" value="20" min="1" max="50" step="1"></div>
</div>
<button class="btn" id="go">Project Growth</button>"""
    js = """
document.getElementById("go").addEventListener("click", function(){
  var o={principal:+document.getElementById("principal").value||0,
         monthly:+document.getElementById("monthly").value||0,
         rate:+document.getElementById("rate").value||0,
         years:+document.getElementById("years").value||20};
  var r=LN.compound(o), rows="";
  r.rows.forEach(function(x){ rows+="<tr><td>"+x.year+"</td><td class='num'>"+LN.money0(x.value)+"</td></tr>"; });
  document.getElementById("results").innerHTML="<p style='margin-top:8px'>Projected value after "+o.years+" years</p><div class='big'>"+LN.money0(r.final)+"</div>"+
  "<p>You contribute "+LN.money0(r.contrib)+" &middot; growth adds <b>"+LN.money0(r.growth)+"</b></p>"+
  "<table><tr><th>Year</th><th class='num'>Balance</th></tr>"+rows+"</table>";
  document.getElementById("results").classList.add("show");
});"""
    content = """
<h2>The eighth wonder of the world</h2>
<p>Compounding means your returns earn their own returns. At 8% a year, money roughly <strong>doubles every 9 years</strong> (Rule of 72: 72 ÷ rate). Starting early beats investing more later:</p>
<ul>
<li>$500/month from age 25 at 8% ≈ <strong>$1.75M</strong> by 65</li>
<li>Waiting until 35 cuts that to about <strong>$745K</strong> — same monthly amount</li>
</ul>"""
    return tool_page("compound-interest-calculator.html",
        "Compound Interest Calculator %d — Investment Growth Projector" % YEAR,
        "Free compound interest calculator: project investment growth with monthly contributions and see year-by-year balances.",
        "Compound Interest Calculator", "Watch your money snowball.", form, js, content)

def extra_page():
    form = """
<div class="row">
<div><label for="principal">Loan balance ($)</label><input id="principal" type="number" value="320000" min="0" step="1000"></div>
<div><label for="rate">Interest rate (%)</label><input id="rate" type="number" value="6.5" min="0" max="20" step="0.05"></div>
</div>
<div class="row">
<div><label for="years">Remaining term (years)</label><input id="years" type="number" value="30" min="1" max="40" step="1"></div>
<div><label for="extra">Extra monthly payment ($)</label><input id="extra" type="number" value="200" min="0" step="25"></div>
</div>
<button class="btn" id="go">Calculate Savings</button>"""
    js = """
document.getElementById("go").addEventListener("click", function(){
  var o={principal:+document.getElementById("principal").value||0,
         rate:+document.getElementById("rate").value||0,
         years:+document.getElementById("years").value||30,
         extra:+document.getElementById("extra").value||0};
  var r=LN.extraPay(o);
  function fmt(m){ var y=Math.floor(m/12); return (y?y+"y ":"")+(m%12)+"m"; }
  document.getElementById("results").innerHTML="<p style='margin-top:8px'>Interest saved</p><div class='big'>"+LN.money0(r.interestSaved)+"</div>"+
  "<table><tr><th>Item</th><th class='num'>Value</th></tr>"+
  "<tr><td>Standard payoff</td><td class='num'>"+fmt(r.baseMonths)+" ("+LN.money0(r.baseInterest)+" interest)</td></tr>"+
  "<tr><td>With +"+LN.money0(o.extra)+"/mo</td><td class='num'>"+fmt(r.newMonths)+" ("+LN.money0(r.newInterest)+" interest)</td></tr>"+
  "<tr><td>Time saved</td><td class='num'>"+fmt(r.monthsSaved)+"</td></tr></table>";
  document.getElementById("results").classList.add("show");
});"""
    content = """
<h2>Small extras, huge savings</h2>
<p>On a $320,000 loan at 6.5% for 30 years, just <strong>$200 extra a month</strong> saves roughly <strong>$105,000 in interest</strong> and pays the loan off about 6&ndash;7 years early. Extra payments go straight to principal, which is why they're so powerful in the early years.</p>
<ul>
<li>One extra payment per year ≈ 4–5 years off a 30-year mortgage</li>
<li>Tell your servicer to apply extras to <strong>principal only</strong></li>
<li>Check your loan has no prepayment penalty (most US mortgages don't)</li>
</ul>"""
    return tool_page("extra-payment-calculator.html",
        "Extra Payment Calculator %d — Mortgage Payoff Accelerator" % YEAR,
        "Free extra payment calculator: see how much interest you save and how many years you cut by adding extra to your monthly loan payment.",
        "Extra Payment Calculator", "How much would an extra $100/month save you?", form, js, content)

# ---------- homepage ----------
def home_page():
    tiles = []
    for s in STATES:
        tiles.append('<a class="tile" href="%s-mortgage-calculator"><b>%s</b><small>avg %.2f%% property tax</small></a>' % (s["slug"], s["name"], s["ptax"]))
    body = """
<div class="hero">
<h1>US Loan &amp; Mortgage Calculators — %(year)d</h1>
<p>Free calculators for mortgages (all 50 states + DC), auto loans, personal loans, credit card payoff and compound growth. Real math, instant results, no signup.</p>
</div>

<h2 class="section">Popular tools</h2>
<div class="grid">
<a class="tile" href="mortgage-calculator"><b>Mortgage Calculator</b><small>Payment + tax + insurance + PMI</small></a>
<a class="tile" href="auto-loan-calculator"><b>Auto Loan Calculator</b><small>Monthly car payment &amp; interest</small></a>
<a class="tile" href="personal-loan-calculator"><b>Personal Loan Calculator</b><small>Payment &amp; total cost</small></a>
<a class="tile" href="credit-card-payoff-calculator"><b>Credit Card Payoff</b><small>Find your debt-free date</small></a>
<a class="tile" href="compound-interest-calculator"><b>Compound Interest</b><small>Investment growth projector</small></a>
<a class="tile" href="extra-payment-calculator"><b>Extra Payment</b><small>Cut years off your loan</small></a>
</div>

<h2 class="section">Mortgage calculators by state</h2>
<p style="color:var(--muted);margin-bottom:14px">Each state page pre-fills the average effective property tax rate for that state.</p>
<div class="grid">%(tiles)s</div>

<div class="card content">
<h2>How to use these calculators</h2>
<p>All tools run 100%% in your browser — nothing you type leaves your device. Estimates are for planning only; actual lender quotes include fees, escrow and local taxes we can't model. For take-home pay math, try our sister site <a href="https://paychecknest.pages.dev/">PaycheckNest</a>.</p>
</div>
""" % {"year": YEAR, "tiles": "".join(tiles)}
    return ("index.html", page("Loan Calculator %d — Mortgage, Auto, Personal & Credit Card | LoanNest" % YEAR,
                               "Free loan calculators for all 50 states: mortgage with property tax & PMI, auto loans, personal loans, credit card payoff and compound interest.",
                               "index.html", body))

# ---------- build ----------
def main():
    os.makedirs(DIST, exist_ok=True)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(DIST, "assets"), dirs_exist_ok=True)

    pages = [home_page(), mortgage_page(), auto_page(), personal_page(), cc_page(), compound_page(), extra_page()]
    for st in STATES:
        pages.append(state_mortgage_page(st))

    for filename, html in pages:
        with open(os.path.join(DIST, filename), "w", encoding="utf-8") as f:
            f.write(html)

    urls = [SITE_URL + ("/" if fn == "index.html" else "/" + fn[:-5]) for fn, _ in pages]
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sitemap.append("<url><loc>%s</loc></url>" % u)
    sitemap.append("</urlset>")
    with open(os.path.join(DIST, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sitemap))
    with open(os.path.join(DIST, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % SITE_URL)
    with open(os.path.join(DIST, INDEXNOW_KEY + ".txt"), "w", encoding="utf-8") as f:
        f.write(INDEXNOW_KEY)

    # Google Search Console HTML-file verification
    with open(os.path.join(DIST, "googlea71fab601229e434.html"), "w", encoding="utf-8") as f:
        f.write("google-site-verification: googlea71fab601229e434.html")

    print("Built %d pages -> %s" % (len(pages), DIST))

if __name__ == "__main__":
    main()
