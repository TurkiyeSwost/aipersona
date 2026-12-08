"""API anahtarı yokken çalışan, kelime sayımına dayalı yerel demo analizi.

Bu bir yapay zekâ modeli değildir. Çıktı, Gemini ile aynı şemayı kullanır.
"""

import re

from schemas import Analysis

WORDS = {
    "direct": {"istiyorum", "istemiyorum", "yapacağım", "kesinlikle", "hayır", "evet", "net"},
    "emotion": {"mutlu", "mutluyum", "üzgün", "üzgünüm", "sevgi", "teşekkür", "teşekkürler", "harika",
                "güzel", "iyi", "memnun", "memnunum", "heyecanlı", "heyecanlıyım", "kaygılı",
                "endişeli", "kızgın"},
    "cautious": {"belki", "sanırım", "galiba", "olabilir", "bazen", "bilmiyorum", "herhalde"},
}


def _lower(text):
    # Python'un lower() işlevi Türkçe I/İ harflerini yanlış dönüştürür.
    return text.replace("İ", "i").replace("I", "ı").lower()


def _sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?…])\s+|\n+", text) if s.strip()]


def demo_analysis(text):
    words = re.findall(r"\w+", _lower(text))
    total = max(len(words), 1)
    sentences = _sentences(text) or [text]

    counts = {key: sum(w in vocab for w in words) for key, vocab in WORDS.items()}
    counts["question"] = text.count("?") + text.count("؟")

    def signal(key, label):
        count = counts[key]
        # Hiç ipucu yoksa 0; aksi halde yoğunlukla orantılı.
        score = 0 if count == 0 else min(100, round(20 + count / total * 300))
        return {"visibility": score, "explanation": f"Demo sayımında {count} {label} bulundu."}

    def example(key):
        for sentence in sentences:
            if key == "question":
                if "?" in sentence or "؟" in sentence:
                    return sentence[:240]
            elif WORDS[key] & set(re.findall(r"\w+", _lower(sentence))):
                return sentence[:240]
        return ""

    labels = {
        "direct": "doğrudan ifade sözcüğü",
        "question": "soru işareti",
        "emotion": "duygu sözcüğü",
        "cautious": "temkinli ifade sözcüğü",
    }
    titles = {
        "direct": "Doğrudan ifadeler",
        "question": "Soru kullanımı",
        "emotion": "Duygu sözcükleri",
        "cautious": "Temkinli ifadeler",
    }
    observations = [
        {"title": titles[key], "detail": f"Metninde {counts[key]} {labels[key]} sayıldı.", "evidence": example(key)}
        for key in titles if counts[key]
    ] or [{"title": "Sınırlı ipucu", "detail": "Demo sözlüğündeki ipuçlarından hiçbiri metninde bulunmadı.", "evidence": ""}]

    direct, cautious = counts["direct"], counts["cautious"]
    directness = "karisik" if direct and cautious else "dogrudan" if direct else "dolayli" if cautious else "belirsiz"

    growth = [{"title": "Örnekle destekle", "detail": "Fikirlerini kısa bir örnekle desteklemeyi dene.", "evidence": ""}]
    if not counts["question"]:
        growth.append({"title": "Soru ekle", "detail": "Karşındakinin ne düşündüğünü açık uçlu bir soruyla sorabilirsin.", "evidence": ""})

    average = len(words) / len(sentences)
    return Analysis.model_validate({
        "headline": "İfade biçimi özeti (demo)",
        "general_assessment": f"Metnin {len(words)} kelime ve {len(sentences)} cümleden oluşuyor. Bu sonuç yalnızca basit sözcük sayımına dayanır.",
        "communication_style": {
            "summary": f"Cümlelerin ortalama {average:.0f} kelime uzunluğunda.",
            "directness": directness,
            "emotional_expression": (
                f"{counts['emotion']} duygu sözcüğü sayıldı; bu, gerçek duygu durumunu göstermez."
                if counts["emotion"] else "Demo sözlüğünde karşılığı olan bir duygu sözcüğü bulunmadı."
            ),
        },
        "signals": {key: signal(key, labels[key]) for key in labels},
        "observations": observations,
        "strengths": [{"title": "Kendini gözden geçirme", "detail": "Kendi ifade biçimini incelemek için bir örnek paylaştın.", "evidence": ""}],
        "growth": growth,
        "limitations": [
            "Demo modu bağlamı, ironiyi ve olumsuzlamayı anlayamaz.",
            "Yalnızca sınırlı bir sözcük listesiyle birebir eşleşme arar; ekli biçimleri kaçırabilir.",
        ],
        "confidence": {"level": "dusuk", "explanation": "Yapay zekâ kullanılmadı; yalnızca sözcük sayımı yapıldı."},
    })
