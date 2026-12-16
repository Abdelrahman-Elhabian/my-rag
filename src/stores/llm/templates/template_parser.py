import os


class TemplateParser:
    def __init__(self, language=None, default_language="en"):
        self.current_path = os.path.dirname(os.path.abspath(__file__))
        self.default_language = default_language
        self.set_language(language or default_language)

    def set_language(self, language: str):
        if not language:
            self.language = self.default_language

        self.language_path = os.path.join(self.current_path, "locales", language)
        if os.path.exists(self.language_path):
            self.language = language

        else:
            self.language = self.default_language

    def get(self, group: str, key: str, vars: dict = {}):
        if not group or not key:
            return None

        group_path = os.path.join(self.language_path, f"{group}.py")
        targeted_language = self.language
        if not os.path.exists(group_path):
            return None
        if not targeted_language:
            targeted_language = self.default_language

        # import group module
        module = __import__(
            f"stores.llm.templates.locales.{targeted_language}.{group}",
            fromlist=[group],
        )

        if not module:
            return None

        key_attribute = getattr(module, key)
        return key_attribute.substitute(vars)
