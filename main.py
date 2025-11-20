from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

text = ""
with open("input.txt", "r") as file:
    text = file.read()

configuration = {
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "lt", "model_name": "lt_core_news_lg"}],
}

provider = NlpEngineProvider(nlp_configuration=configuration)
nlp_engine = provider.create_engine()
anon_engine = AnonymizerEngine()

analyzer = AnalyzerEngine(
    nlp_engine=nlp_engine,
    supported_languages=["lt"],
)
results = analyzer.analyze(text=text, language="lt")

anon_results = anon_engine.anonymize(
    text=text,
    analyzer_results=results,
    operators={
        "PERSON": OperatorConfig("replace", {"new_value": "[PERSON]"}),
        "EMAIL_ADDRESS": OperatorConfig("replace", {"new_value": "[EMAIL]"}),
        "PHONE_NUMBER": OperatorConfig("replace", {"new_value": "[PHONE]"}),
        "LOCATION": OperatorConfig("keep"),
        "DATE_TIME": OperatorConfig("keep"),
        "DEFAULT": OperatorConfig("replace", {"new_value": "[REDACTED]"}),
    },
)

print(anon_results.text)
