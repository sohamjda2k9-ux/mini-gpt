import re
import time
import requests
from bs4 import BeautifulSoup
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pyttsx3

# ——— Text-to-Speech Setup ———
engine = pyttsx3.init()
engine.setProperty('rate', 200)
def speak(text):
    engine.say(text)
    engine.runAndWait()

HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}

def scrape_paras(url, max_paras=5, keywords=None):
    """
    Fetch up to max_paras paragraphs from a URL, strip citations,
    and (if keywords provided) prioritize paragraphs containing them.
    """
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        raw = soup.find_all("p")
        cleaned = []
        for p in raw:
            txt = p.get_text().strip()
            txt = re.sub(r"\[\d+\]", "", txt)    # remove [1], [2], etc.
            if len(txt) < 40:
                continue
            if keywords:
                if any(kw.lower() in txt.lower() for kw in keywords):
                    cleaned.append(txt)
            else:
                cleaned.append(txt)
            if len(cleaned) >= max_paras:
                break
        if not cleaned:
            cleaned = [f"(No usable content from {url})"]
        return cleaned
    except Exception as e:
        return [f"(Error scraping {url}: {e})"]

# ——— Preload Generic Pages ———
print("📡 Starting Mini-GPT… Preloading generic pages.")
business_generic = scrape_paras("https://en.wikipedia.org/wiki/Business", max_paras=5)
sports_generic   = scrape_paras("https://en.wikipedia.org/wiki/Sport",    max_paras=5)
quantum_generic  = scrape_paras("https://www.britannica.com/science/quantum-mechanics-physics", 
                                max_paras=5)

# ——— Main Loop ———
while True:
    query = input("\n💬 Ask about business, sports, quantum mechanics (or 'exit'): ").strip()
    if query.lower() in ("exit","quit"):
        print("👋 Goodbye!")
        break

    q_lower = query.lower()

    # ——— Quantum Mechanics Section ———
    if "quantum" or "machannics" in q_lower:
        # If user asked about "equation(s)", return a core list:
        if "equation" in q_lower:
            equations = [
                "• Schrödinger Equation (Time-Dependent):\n  iħ ∂ψ(r,t)/∂t = Ĥ ψ(r,t)",
                "• Schrödinger Equation (Time-Independent):\n  Ĥ ψ = E ψ",
                "• Heisenberg Uncertainty Principle:\n  Δx · Δp ≥ ħ/2",
                "• Canonical Commutation Relation:\n  [x, p] = iħ",
                "• de Broglie Relation:\n  p = h/λ"
            ]
            answer = "\n\n".join(equations)
            label = "QUANTUM EQUATIONS"
        else:
            # Fallback to Britannica for other quantum queries
            paras = scrape_paras(
                "https://www.britannica.com/science/quantum-mechanics-physics",
                max_paras=5,
                keywords=["definition","history","principle","measurement"]
            )
            answer = "\n\n".join(paras)
            label = "QUANTUM MECHANICS (Britannica)"

    # ——— Volleyball Special Case ———
    elif "volleyball" in q_lower:
        paras = scrape_paras(
            "https://www.javelinsportsinc.com/posts/how-volleyball-is-played-a-step-by-step-guide",
            max_paras=5,
            keywords=["rule","serve","attack","court"]
        )
        answer = "\n\n".join(paras)
        label = "VOLLEYBALL (Javelin Sports)"

    # ——— Badminton Special Case ———
    elif "badminton" in q_lower or "bedminton" in q_lower:
        paras = scrape_paras(
            "https://en.wikipedia.org/wiki/Badminton",
            max_paras=5,
            keywords=["rule","serve","rally","court"]
        )
        answer = "\n\n".join(paras)
        label = "BADMINTON (Wikipedia)"

    else:
        # ——— Specific Wikipedia Lookup for Other Topics ———
        term = re.sub(r"^(what is|define|how to)\s+", "", q_lower).split("?")[0].strip()
        wiki_term = term.title().replace(" ","_")
        paras = scrape_paras(
            f"https://en.wikipedia.org/wiki/{wiki_term}",
            max_paras=3,
            keywords=[term]
        )
        if paras and not paras[0].startswith("(No usable") and not paras[0].startswith("(Error"):
            answer = "\n\n".join(paras)
            label = f"{wiki_term.replace('_',' ')} (Wikipedia)"
        else:
            # ——— Fallback: Generic Business vs Sports vs Quantum ———
            corpus = business_generic + sports_generic + quantum_generic + [query]
            vec = TfidfVectorizer(stop_words="english")
            X = vec.fit_transform(corpus)
            sims = cosine_similarity(X[-1], X[:-1])[0]

            # split similarity scores
            lb = len(business_generic)
            ls = len(sports_generic)
            biz_sims  = sims[:lb]
            sprt_sims = sims[lb:lb+ls]
            qtm_sims  = sims[lb+ls:]

            best = max(
                (max(biz_sims or [0]), "BUSINESS"),
                (max(sprt_sims or [0]), "SPORTS"),
                (max(qtm_sims or [0]), "QUANTUM")
            )[1]

            if best == "BUSINESS":
                answer = "\n\n".join(business_generic)
                label = "BUSINESS (generic)"
            elif best == "SPORTS":
                answer = "\n\n".join(sports_generic)
                label = "SPORTS (generic)"
            else:
                answer = "\n\n".join(quantum_generic)
                label = "QUANTUM MECHANICS (generic)"

    # ——— Print & Speak ———
    print(f"\n🤖 Answer from {label}:\n{answer}\n")
    speak(answer)

    print("🔄 Ask more questions, or type 'exit'.")
    time.sleep(1)
    speak("You can ask more questions, or say exit to quit.")
