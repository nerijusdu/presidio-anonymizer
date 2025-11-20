"""Text anonymizer module using Presidio."""

from typing import cast

from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

model_map = {
    "lt": "lt_core_news_lg",
    "en": "en_core_web_lg",
}


class TextAnonymizer:
    """Handles text anonymization using Presidio."""

    def __init__(self):
        self._initialize_engines()

    def _initialize_engines(self):
        configuration = {
            "nlp_engine_name": "spacy",
            "models": [
                {
                    "lang_code": "lt",
                    "model_name": "lt_core_news_lg"
                },
                {
                    "lang_code": "en",
                    "model_name": "en_core_web_lg"
                }
            ],
        }

        provider = NlpEngineProvider(nlp_configuration=configuration)
        nlp_engine = provider.create_engine()
        self.anon_engine = AnonymizerEngine()

        self.analyzer = AnalyzerEngine(
            nlp_engine=nlp_engine,
            supported_languages=["lt", "en"],
        )

    def anonymize(
        self,
        text: str,
        language: str = "lt",
        operators: dict | None = None,
    ) -> str:
        if not text or not isinstance(text, str):
            raise ValueError("Text must be a non-empty string")

        results = cast(list, self.analyzer.analyze(
            text=text, language=language))

        if operators is None:
            operators = self._get_default_operators()
        else:
            operators = self._parse_operators(operators)

        anon_results = self.anon_engine.anonymize(
            text=text,
            analyzer_results=results,
            operators=operators,
        )

        return anon_results.text

    @staticmethod
    def _get_default_operators() -> dict:
        return {
            "PERSON": OperatorConfig("replace", {"new_value": "[PERSON]"}),
            "EMAIL_ADDRESS": OperatorConfig("replace", {"new_value": "[EMAIL]"}),
            "PHONE_NUMBER": OperatorConfig("replace", {"new_value": "[PHONE]"}),
            "LOCATION": OperatorConfig("keep"),
            "DATE_TIME": OperatorConfig("keep"),
            "DEFAULT": OperatorConfig("replace", {"new_value": "[REDACTED]"}),
        }

    @staticmethod
    def _parse_operators(operators: dict) -> dict:
        parsed = {}
        for entity_type, config in operators.items():
            if isinstance(config, OperatorConfig):
                parsed[entity_type] = config
            elif isinstance(config, dict):
                op_type = config.get("type", "replace")
                params = config.get("params", {})
                parsed[entity_type] = OperatorConfig(op_type, params)
            else:
                raise ValueError(f"Invalid operator config for {
                                 entity_type}: {config}")
        return parsed
