from foundry_local_sdk import (
    ChatSession,
    Configuration,
    FoundryLocalManager,
    MessageItem,
    Request,
    RequestOptions,
    SearchOptions,
    TextItem
)


class LocalModel:
    def __init__(self):
        FoundryLocalManager.initialize(
            Configuration(app_name="it-support-agent")
        )

        self.manager = FoundryLocalManager.instance

        providers = self.manager.discover_eps()

        missing = [
            provider.name
            for provider in providers
            if not provider.is_registered
        ]

        if missing:
            self.manager.download_and_register_eps(missing)

        self.model = self.manager.catalog.get_model("phi-4-mini")

        if self.model is None:
            raise RuntimeError("Phi-4 Mini is unavailable.")

        print("Selected model:", self.model.id)

        if not self.model.is_cached:
            print("Downloading Phi-4 Mini...")

            self.model.download(
                lambda progress: print(
                    f"\rDownload: {progress:.1f}%",
                    end="",
                    flush=True
                )
            )

            print()

        print("Loading model...", flush=True)
        self.model.load()
        print("Model ready.", flush=True)

    def generate(self, system_prompt, question):
        answer = []

        with ChatSession(self.model) as session:
            session.set_options(
                RequestOptions(
                    search=SearchOptions(
                        temperature=0.1,
                        max_output_tokens=200
                    )
                )
            )

            with Request() as request:
                request.add_item(
                    MessageItem.system(system_prompt)
                )

                request.add_item(
                    MessageItem.user(question)
                )

                with session.process_request(request) as response:
                    for item in response:
                        if isinstance(item, TextItem):
                            answer.append(item.text)

                        elif isinstance(item, MessageItem):
                            for part in item.parts:
                                if isinstance(part, TextItem):
                                    answer.append(part.text)

        return "".join(answer).strip()

    def close(self):
        if self.model.is_loaded:
            self.model.unload()

        self.manager.close()


if __name__ == "__main__":
    local_model = LocalModel()

    try:
        response = local_model.generate(
            "You are an IT support assistant. Answer concisely.",
            "What does multifactor authentication mean?"
        )

        print("\nPhi response:")
        print(response)

    finally:
        local_model.close()