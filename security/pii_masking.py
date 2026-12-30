
from functools import lru_cache

from presidio_analyzer import (
    AnalyzerEngine,
    Pattern,
    PatternRecognizer
)

from presidio_anonymizer import AnonymizerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider


# --------------------------------------------------
# ANALYZER INITIALIZATION
# --------------------------------------------------

def create_analyzer():

    configuration = {
        "nlp_engine_name": "spacy",
        "models": [
            {
                "lang_code": "en",
                "model_name": "en_core_web_lg"
            }
        ]
    }

    provider = NlpEngineProvider(
        nlp_configuration=configuration
    )

    nlp_engine = provider.create_engine()

    analyzer = AnalyzerEngine(
        nlp_engine=nlp_engine,
        supported_languages=["en"]
    )

    # Custom Indian PAN recognizer
    pan_pattern = Pattern(
        name="india_pan_pattern",
        regex=r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
        score=0.85
    )

    pan_recognizer = PatternRecognizer(
        supported_entity="IN_PAN",
        patterns=[pan_pattern],
        context=["PAN", "Permanent Account Number"]
    )

    analyzer.registry.add_recognizer(pan_recognizer)

    return analyzer


@lru_cache(maxsize=1)
def get_analyzer():
    return create_analyzer()


@lru_cache(maxsize=1)
def get_anonymizer():
    return AnonymizerEngine()


# --------------------------------------------------
# PII DETECTION
# --------------------------------------------------

def detect_pii(text):

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if not text.strip():
        return []

    analyzer = get_analyzer()

    results = analyzer.analyze(
        text=text,
        language="en",
        entities=[
            "PERSON",
            "EMAIL_ADDRESS",
            "PHONE_NUMBER",
            "LOCATION",
            "CREDIT_CARD",
            "IBAN_CODE",
            "IN_PAN"
        ]
    )

    return [
        {
            "entity_type": result.entity_type,
            "start": result.start,
            "end": result.end,
            "score": round(result.score, 2)
        }
        for result in results
    ]


# --------------------------------------------------
# PII MASKING
# --------------------------------------------------

def mask_pii(text):

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if not text.strip():
        return text

    analyzer = get_analyzer()
    anonymizer = get_anonymizer()

    results = analyzer.analyze(
        text=text,
        language="en",
        entities=[
            "PERSON",
            "EMAIL_ADDRESS",
            "PHONE_NUMBER",
            "LOCATION",
            "CREDIT_CARD",
            "IBAN_CODE",
            "IN_PAN"
        ]
    )

    anonymized_result = anonymizer.anonymize(
        text=text,
        analyzer_results=results
    )

    return anonymized_result.text
