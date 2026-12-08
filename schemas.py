"""Analiz çıktısının şeması ve doğrulaması.

Aynı modeller hem Gemini'ye gönderilen JSON şemasını üretir hem de dönen yanıtı
doğrular. Beklenmeyen alanlar atılır, aşırı uzun metin ve listeler kırpılır,
eksik alan veya yanlış tür ise yanıtın reddedilmesine yol açar.
"""

from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field


def _clip(limit):
    def clip(value):
        return value.strip()[:limit] if isinstance(value, str) else value
    return BeforeValidator(clip)


def _first(count):
    return BeforeValidator(lambda v: v[:count] if isinstance(v, list) else v)


def _clamp(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("sayı bekleniyor")
    return round(max(0, min(100, value)))


Title = Annotated[str, _clip(120), Field(min_length=1)]
Body = Annotated[str, _clip(900), Field(min_length=1)]
Quote = Annotated[str, _clip(240)]


class _Model(BaseModel):
    model_config = ConfigDict(extra="ignore")


class CommunicationStyle(_Model):
    summary: Body = Field(description="İletişim tarzının kısa, ihtiyatlı anlatımı")
    directness: Literal["dogrudan", "dolayli", "karisik", "belirsiz"]
    emotional_expression: Body = Field(description="Duyguların metinde nasıl ifade edildiği")


class Signal(_Model):
    visibility: Annotated[int, BeforeValidator(_clamp)] = Field(
        description="0-100: sinyalin bu metinde ne kadar görünür olduğu. Hiç yoksa 0."
    )
    explanation: Body


class Signals(_Model):
    direct: Signal
    question: Signal
    emotion: Signal
    cautious: Signal


class Insight(_Model):
    title: Title
    detail: Body
    evidence: Quote = Field(
        description="Metinden birebir kısa alıntı. Uygun alıntı yoksa boş dize."
    )


Insights = Annotated[list[Insight], _first(5)]


class Confidence(_Model):
    level: Literal["dusuk", "orta", "yuksek"]
    explanation: Body


class Analysis(_Model):
    headline: Title
    general_assessment: Body
    communication_style: CommunicationStyle
    signals: Signals
    observations: Insights = Field(min_length=1)
    strengths: Insights
    growth: Insights = Field(min_length=1)
    limitations: Annotated[list[Body], _first(5)]
    confidence: Confidence


SIGNAL_NAMES = {
    "direct": "Doğrudan ifade",
    "question": "Soru sorma",
    "emotion": "Duygu kelimeleri",
    "cautious": "Temkinli dil",
}

DISCLAIMER = (
    "Bu bir kişilik testi veya psikolojik değerlendirme değildir. Grafikler kişilik "
    "puanı değil, yalnızca bu metindeki dil sinyallerinin görünürlüğünü gösterir."
)

SHORT_TEXT_WORDS = 30


def _normalize(text):
    text = text.replace("İ", "i").replace("I", "ı").lower()
    for quote in "“”„«»\"'‘’":
        text = text.replace(quote, "")
    return " ".join(text.split()).strip(" .…,;:")


def to_response(analysis, source_text, mode):
    """Doğrulanmış analizi frontend'in beklediği sözlüğe dönüştürür."""
    data = analysis.model_dump()
    haystack = _normalize(source_text)

    # Metinde gerçekten geçmeyen "alıntılar" gösterilmez (uydurma kanıta karşı).
    for key in ("observations", "strengths", "growth"):
        for item in data[key]:
            quote = _normalize(item["evidence"])
            if not quote or quote not in haystack:
                item["evidence"] = ""

    data["signals"] = [
        {"key": key, "name": name, "score": data["signals"][key]["visibility"],
         "explanation": data["signals"][key]["explanation"]}
        for key, name in SIGNAL_NAMES.items()
    ]

    if len(source_text.split()) < SHORT_TEXT_WORDS and data["confidence"]["level"] != "dusuk":
        data["confidence"] = {
            "level": "dusuk",
            "explanation": f"Metin {SHORT_TEXT_WORDS} kelimeden kısa olduğu için kanıt sınırlıdır.",
        }

    data["disclaimer"] = DISCLAIMER
    data["mode"] = mode
    return data
