class QueryNormalizer:

    @staticmethod
    def normalize(query):

        replacements = {

            "kya hota h": "",
            "kya hai": "",
            "samjhao": "",
            "samjha": "",
            "detail me": "in detail",

            "xss": "cross site scripting",
            "sqli": "sql injection",
            "csrf": "cross site request forgery",
            "rce": "remote code execution"
        }

        q = query.lower()

        for old, new in replacements.items():

            q = q.replace(old, new)

        return q.strip()