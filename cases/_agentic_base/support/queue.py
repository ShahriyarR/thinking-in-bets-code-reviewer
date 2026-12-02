class SupportQueue:
    def __init__(self):
        self.items = []

    def enqueue(self, item) -> None:
        self.items.append(item)


support_queue = SupportQueue()
