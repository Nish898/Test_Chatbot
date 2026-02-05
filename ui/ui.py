"""NiceGUI UI: thin demo, backend streaming it shows.

UI must be thin; business logic in backend kept it is.
"""
from nicegui import ui
import asyncio
import httpx


@ui.page("/")
def index():
    ui.markdown("## RAG Chatbot Demo")
    messages = ui.column().style("max-height: 400px; overflow: auto; padding: 8px;")
    status = ui.label("Idle")

    async def on_submit():
        status.set_text("Received")
        try:
            messages.clear()
        except Exception:
            pass
        question = input_box.value or ""
        status.set_text("Searching")
        async with httpx.AsyncClient() as client:
            # Streaming via SSE-like text
            status.set_text("Generating")
            async with client.stream("POST", "http://127.0.0.1:8000/chat/stream", json={"question": question}) as r:
                async for line in r.aiter_lines():
                    if not line:
                        continue
                    if line.startswith("data:"):
                        payload = line[len("data:"):].strip()
                        try:
                            ui.markdown(payload, parent=messages)
                        except Exception:
                            ui.label(payload, parent=messages)
        status.set_text("Done")

    with ui.row():
        input_box = ui.input(label="Ask a question")
        ui.button("Send", on_click=lambda: asyncio.create_task(on_submit()))


if __name__ in {"__main__", "__mp_main__"}:
    ui.run(title="RAG Chatbot Demo", reload=True)
