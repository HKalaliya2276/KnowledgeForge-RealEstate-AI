COMMON_TYPOS = {

    "xxs": "xss",

    "sqli": "sql injection",

    "rce": "remote code execution",

    "lfi": "local file inclusion",

    "rfi": "remote file inclusion"
}


class QueryRewriter:

    @staticmethod
    def rewrite(query):

        words = query.lower().split()

        corrected = []

        for word in words:

            corrected.append(

                COMMON_TYPOS.get(
                    word,
                    word
                )
            )

        return " ".join(corrected)