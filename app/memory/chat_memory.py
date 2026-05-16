class ChatMemory:

    def __init__(

        self,

        max_messages=6
    ):

        self.max_messages = max_messages

        self.messages = []

    def add_user_message(

        self,

        message
    ):

        self.messages.append({

            "role": "user",

            "content": message
        })

        self.trim_memory()

    def add_assistant_message(

        self,

        message
    ):

        self.messages.append({

            "role": "assistant",

            "content": message
        })

        self.trim_memory()

    def trim_memory(self):

        if len(self.messages) > self.max_messages:

            self.messages = self.messages[
                -self.max_messages:
            ]

    def get_context(self):

        memory_text = ""

        for msg in self.messages:

            role = msg["role"].upper()

            content = msg["content"]

            memory_text += (

                f"{role}: {content}\n\n"
            )

        return memory_text