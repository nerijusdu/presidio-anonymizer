"""REST API for text anonymization using Presidio."""

import os
from flask import Flask, request, jsonify
from anonymizer import TextAnonymizer

app = Flask(__name__)

# Production settings
app.config['ENV'] = os.getenv('FLASK_ENV', 'production')
app.config['DEBUG'] = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

anonymizer = None


def get_anonymizer():
    """Lazy load the anonymizer on first use."""
    global anonymizer
    if anonymizer is None:
        anonymizer = TextAnonymizer()
    return anonymizer


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok"}), 200


@app.route("/anonymize", methods=["POST"])
def anonymize():
    """Anonymize text endpoint.

    Request JSON:
    {
        "text": "Text to anonymize",
        "language": "lt" (optional, defaults to "lt"),
        "operators": {
            "PERSON": {"type": "replace", "params": {"new_value": "[PERSON]"}},
            ...
        } (optional, uses defaults if not provided)
    }

    Response:
    {
        "anonymized_text": "Result text",
        "success": true
    }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "error": "Request body must be JSON",
                "success": False
            }), 400

        text = data.get("text")
        language = data.get("language", "lt")
        operators = data.get("operators")

        # Validate input
        if not text:
            return jsonify({
                "error": "Text field is required and must not be empty",
                "success": False
            }), 400

        if not isinstance(text, str):
            return jsonify({
                "error": "Text field must be a string",
                "success": False
            }), 400

        anon = get_anonymizer()
        anonymized_text = anon.anonymize(
            text=text, language=language, operators=operators)

        return jsonify(
            {"anonymized_text": anonymized_text, "success": True}
        ), 200

    except ValueError as e:
        return jsonify({"error": str(e), "success": False}), 400
    except Exception as e:
        return jsonify({
            "error": f"Internal server error: {str(e)}",
            "success": False
        }), 500


@app.route("/anonymize_batch", methods=["POST"])
def anonymize_batch():
    """Anonymize multiple texts in a batch.

    Request JSON:
    {
        "texts": ["text1", "text2", ...],
        "language": "lt" (optional),
        "operators": {...} (optional)
    }

    Response:
    {
        "anonymized_texts": ["result1", "result2", ...],
        "success": true
    }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "error": "Request body must be JSON",
                "success": False
            }), 400

        texts = data.get("texts", [])
        language = data.get("language", "lt")
        operators = data.get("operators")

        if not isinstance(texts, list) or len(texts) == 0:
            return jsonify({
                "error": "Texts field must be a non-empty list",
                "success": False
            }), 400

        anon = get_anonymizer()
        anonymized_texts = []

        for text in texts:
            if not isinstance(text, str):
                return jsonify({
                    "error": "All items in texts list must be strings",
                    "success": False
                }), 400
            anonymized_texts.append(anon.anonymize(
                text=text, language=language, operators=operators))

        return jsonify(
            {"anonymized_texts": anonymized_texts, "success": True}
        ), 200

    except ValueError as e:
        return jsonify({"error": str(e), "success": False}), 400
    except Exception as e:
        return jsonify({
            "error": f"Internal server error: {str(e)}",
            "success": False
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"error": "Endpoint not found", "success": False}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    """Handle 405 errors."""
    return jsonify({"error": "Method not allowed", "success": False}), 405


if __name__ == "__main__":
    # In production, use Gunicorn instead: gunicorn -w 4 -b 0.0.0.0:5000 main:app
    port = int(os.getenv('PORT', 5000))
    app.run(host="0.0.0.0", port=port, debug=app.config['DEBUG'])
