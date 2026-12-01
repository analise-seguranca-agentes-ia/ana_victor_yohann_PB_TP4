import asyncio
import json

from pathlib import Path
from agents import Runner
from agent import support_agent

DEMO_MESSAGES = [
    "Hi! I was charged two times for my last purchase. Could you help me?",
    "What does the classification category means? Does it means that my problem is solved?",
    "What information should I send to the attendant so they can verify my situation?"
]

def _record_tool_activity(result, transcript_lines: list[str]) -> None:
    """Record actual function-tool results from this Runner.run execution."""
    for item in result.new_items:
        raw_item = getattr(item, "raw_item", None)
        item_type = getattr(raw_item, "type", None)

        if item_type == "function_call":
            name = getattr(raw_item, "name", "ferramenta")
            transcript_lines.append(f"Ferramenta chamada: {name}")
        elif item_type == "function_call_output":
            output = getattr(raw_item, "output", "")

            try:
                parsed = json.loads(output) if isinstance(output, str) else output
                formatted = json.dumps(parsed, ensure_ascii=False, indent=2)
            except (TypeError, ValueError):
                formatted = str(output)

            transcript_lines.append("Retorno da ferramenta:")
            transcript_lines.append(formatted)

async def main() -> None:
    conversation_history = []
    transcript_lines = [
        "DEMONSTRAÇÃO - AGENTE DE ATENDIMENTO AO CLIENTE",
        "Integração: OpenAPI Agents SDK -> function_tool -> POST /classify"
    ]

    for turn_number, user_message in enumerate(DEMO_MESSAGES, start=1):
        print(f"\n[Turno {turn_number}] Cliente: {user_message}")
        transcript_lines.append(f"Turno {turn_number} — Cliente: {user_message}")

        result = await Runner.run(
            support_agent,
            conversation_history + [{"role": "user", "content": user_message}],
        )

        _record_tool_activity(result, transcript_lines)

        assistant_message = str(result.final_output)
        print(f"[Turno {turn_number}] Agente: {assistant_message}")
        transcript_lines.append(f"Turno {turn_number} — Agente: {assistant_message}")
        transcript_lines.append("")

        conversation_history = result.to_input_list()

    transcript_path = Path(__file__).with_name("conversation_demo.txt")
    transcript_path.write_text("\n".join(transcript_lines), encoding="utf-8")
    print(f"\nTranscrição salva em: {transcript_path}")

if __name__ == "__main__":
    asyncio.run(main())