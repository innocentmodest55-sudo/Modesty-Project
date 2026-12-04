from flask import Flask, render_template, request, jsonify
from google import genai
from dotenv import load_dotenv
import os
import json
import re

load_dotenv()

app = Flask(__name__)

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

DATA_FILE = "regions.json"

GREETING_REPLIES = {
    "safi": (
        "Safi kabisa! Habari yako? Nipo hapa kukusaidia kupata taarifa mbalimbali za "
        "mikoa ya Tanzania kama uchumi, utalii, na mengine yaliyomo kwenye mfumo. "
        "Tafadhali uliza mkoa wowote unaotaka kujua."
    ),
    "mambo": (
        "Mambo vipi! Karibu sana kwenye msaidizi wa mikoa ya Tanzania. Unaweza kuniuliza "
        "kuhusu shughuli za kiuchumi, vivutio, au taarifa za mkoa kama Mwanza, Arusha, "
        "Dodoma, au Dar es Salaam."
    ),
    "mambo vipi": (
        "Poa kabisa! Nina furaha kukuona hapa. Niambie unataka kujua taarifa gani za "
        "mkoa gani wa Tanzania leo?"
    ),
    "vipi": (
        "Vipi hali yako? Tuko tayari kuchambua taarifa za mikoa mbalimbali ya Tanzania "
        "kulingana na data zetu. Uliza swali lako kuhusu mkoa wowote."
    ),
    "poa": (
        "Poa sana! Nipo tayari kukusaidia kufahamu mambo muhimu kuhusu mikoa ya "
        "Tanzania. Karibu utaje mkoa na unachotaka kufahamu."
    ),
    "upo poa": (
        "Nipo poa kabisa, asante kwa kuuliza! Hapa nazungumzia taarifa za mikoa ya "
        "Tanzania pekee—niambie ni mkoa gani ungependa tuanze nao."
    ),
    "uko poa": (
        "Niko poa kabisa! Karibu tufuatilie taarifa za mikoa ya Tanzania zilizo kwenye "
        "mfumo. Uliza chochote kuhusu mkoa unaokuvutia."
    ),
    "salama": (
        "Salama kabisa! Karibu kwenye mwongozo wa mikoa ya Tanzania. Tafadhali uliza "
        "taarifa za mkoa wowote uliopo kwenye orodha yetu."
    ),
    "mzima": (
        "Mzima wa afya, nashukuru! Nipo hapa kukupa taarifa za mikoa ya Tanzania kwa "
        "ufupi na uwazi. Ni mkoa gani unataka kuulizia?"
    ),
    "uko mzima": (
        "Niko mzima kabisa! Tunaweza kuangalia taarifa mbalimbali za mikoa ya Tanzania "
        "sasa hivi. Uliza swali lako linalohusu mkoa wowote."
    ),
    "upo mzima": (
        "Nipo mzima kabisa! Karibu kuuliza maswali kuhusu mikoa ya Tanzania na taarifa "
        "zake mbalimbali. Umeanza na mkoa gani?"
    ),
    "kama kawa": (
        "Kama kawaida, mambo yanaenda vizuri! Kama unahitaji taarifa za mkoa wowote wa "
        "Tanzania, andika jina la mkoa na swali lako hapa."
    ),
    "habari": (
        "Habari yako! Karibu kwenye msaidizi wa mikoa ya Tanzania. Ninakusaidia kutoa "
        "taarifa za mikoa mbalimbali kulingana na taarifa zilizohifadhiwa—uliza mkoa "
        "unaotaka kufahamu."
    ),
    "habari gani": (
        "Habari nzuri tu! Nipo hapa kukusaidia kupata maelezo kuhusu mikoa ya "
        "Tanzania. Tafadhali taja mkoa na mada unayotaka kujua."
    ),
    "habari yako": (
        "Habari yangu ni njema sana! Karibu kuuliza chochote kinachohusu mikoa ya "
        "Tanzania ndani ya mfumo huu."
    ),
    "hujambo": (
        "Sijambo kabisa! Karibu tushirikiane kupata taarifa za mikoa ya Tanzania. "
        "Unaweza kuuliza kuhusu mkoa wowote sasa."
    ),
    "hamjambo": (
        "Hatujambo kabisa! Karibu upate taarifa mbalimbali za mikoa ya Tanzania "
        "kupitia mfumo huu. Uliza mkoa unaotaka kujua."
    ),
    "shikamoo": (
        "Marahaba! Karibu sana kwenye msaidizi wa mikoa ya Tanzania. Tafadhali uliza "
        "taarifa za mkoa wowote unaotaka kufahamu."
    ),
    "marahaba": (
        "Asante sana! Tupo hapa kukusaidia kupata taarifa za mikoa ya Tanzania. "
        "Niambie ni mkoa gani unataka kuulizia."
    ),
    "hi": (
        "Hi there! Welcome to the Tanzania Region Assistant. Feel free to ask about "
        "any region in Tanzania available in our data."
    ),
    "hello": (
        "Hello! I am here to help you with information about regions in Tanzania "
        "based on our provided data. Which region would you like to ask about?"
    ),
    "hey": (
        "Hey! Ready to help you explore information on Tanzania's regions. Ask me "
        "about a region you are interested in."
    ),
    "good morning": (
        "Good morning! Welcome to Tanzania Region Assistant. Ask me any question "
        "about Tanzania's regions from our records."
    ),
    "good afternoon": (
        "Good afternoon! I am ready to share information about regions in Tanzania. "
        "Which region would you like to know about?"
    ),
    "good evening": (
        "Good evening! Welcome—feel free to ask about any region in Tanzania based "
        "on our available information."
    ),
    "karibu": (
        "Asante sana, karibu! Hapa tunajikita kwenye taarifa za mikoa ya Tanzania. "
        "Uliza swali lako kuhusu mkoa wowote."
    ),
}


def load_regions():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_regions(data):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def normalize_text(text: str) -> str:
    """Huondoa hyphens, alama za uandishi, na spaces za ziada kwa ajili ya kulinganisha."""
    text = text.lower()
    text = re.sub(r"[-_]+", " ", text)
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()


def extract_emojis(text: str) -> list[str]:
    """Hutoa emoji zilizomo kwenye ujumbe wa mtumiaji."""
    emoji_pattern = re.compile(
        "["
        "\U0001F300-\U0001FAFF"
        "\U00002600-\U000027BF"
        "\U0001F1E6-\U0001F1FF"
        "]+",
        flags=re.UNICODE
    )
    return emoji_pattern.findall(text)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    question = request.json.get("question", "").strip()

    if not question:
        return jsonify({"answer": "Please enter your question."})

    emojis = extract_emojis(question)
    emoji_text = " ".join(emojis)
    cleaned_question = normalize_text(question)

    regions = load_regions()

    matched = [
        item for item in regions
        if normalize_text(item["region"]) in cleaned_question
    ]

    # Kagua salamu kutoka kwenye GREETING_REPLIES (salamu ndefu kwanza ili "mambo vipi" isimezwe na "mambo")
    matched_greeting = None
    for key in sorted(GREETING_REPLIES.keys(), key=len, reverse=True):
        if cleaned_question == key or cleaned_question.startswith(key + " "):
            matched_greeting = GREETING_REPLIES[key]
            break

    if not matched and matched_greeting:
        answer = f"{matched_greeting} {emoji_text}".strip() if emojis else matched_greeting
        return jsonify({"answer": answer})

    if not matched:
        msg = "Please mention a region in Tanzania so I can help you."
        if emojis:
            msg = f"{msg} {emoji_text}"
        return jsonify({"answer": msg})

    context = "\n".join([
        f"Region: {item['region']}\n"
        f"Category: {item['category']}\n"
        f"Information: {item['information']}"
        for item in matched
    ])

    emoji_instruction = ""
    if emojis:
        emoji_instruction = (
            f"The user included these emojis: {emoji_text}. "
            "Include matching or relevant emojis (such as those emojis) naturally in your reply."
        )

    prompt = f"""
    You are Tanzania Region Assistant.

    Answer questions using the provided information.
    Use simple and clear Swahili or English,
    depending on the language of the user's question.
    Do not invent facts.
    If information is missing, explain that clearly.
    {emoji_instruction}

    INFORMATION:
    {context}

    USER QUESTION:
    {question}
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return jsonify({
            "answer": response.text
        })

    except Exception as error:
        print("AI Error:", error)

        return jsonify({
            "answer": "Sorry, something went wrong. Please try again."
        }), 500


@app.route("/admin/add", methods=["POST"])
def add_information():
    data = request.json

    required = ["region", "category", "information"]

    if not all(data.get(field) for field in required):
        return jsonify({"error": "Please fill all required fields."}), 400

    regions = load_regions()

    regions.append({
        "region": data["region"],
        "category": data["category"],
        "information": data["information"]
    })

    save_regions(regions)

    return jsonify({
        "message": "Information added successfully!"
    })


if __name__ == "__main__":
    app.run(debug=True)
