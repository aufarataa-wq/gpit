# GPIT conversational data standard

GPIT must learn how people actually communicate, not memorize a stack of isolated worksheet questions. The supervised dataset therefore uses complete, natural multi-turn conversations in JSONL. Each line is one independent conversation:

    {"messages":[{"role":"system","content":"You are a clear and honest Indonesian assistant."},{"role":"user","content":"Aku bingung kenapa hujan bisa turun."},{"role":"assistant","content":"Hujan terjadi ketika uap air di udara mendingin lalu mengembun menjadi titik-titik air di awan. Saat titik-titik itu cukup berat, air jatuh sebagai hujan."},{"role":"user","content":"Berarti awannya seperti tempat menyimpan air?"},{"role":"assistant","content":"Sebagai gambaran sederhana, iya. Tetapi awan bukan wadah padat. Awan adalah kumpulan tetes air kecil atau kristal es yang melayang di udara."}]}

This is a format example only, not a claim that this example or any other corpus has been approved or used for training.

## What a useful conversation set contains

- Casual conversation: greetings, small talk, unclear wording, short follow-ups, and changes of topic.
- General knowledge: science, technology, history, geography, culture, daily life, and explanations at different levels.
- Practical help: planning, comparing options, troubleshooting, writing assistance, and step-by-step explanations.
- Multi-turn context: follow-up questions that depend on earlier turns, corrections, clarifications, and references such as "yang tadi".
- Honest uncertainty: questions with missing information, disputed facts, or facts that may have changed. The assistant should ask for context or say what it cannot verify.
- Natural Indonesian: formal and informal wording, spelling variations, concise and detailed answers, and respectful language.
- Safe boundaries: conversations that demonstrate when to decline unsafe requests and offer a safer direction.

Do not build the set mainly from multiple-choice tests, school exercises, FAQ pairs, or repeated templates. Those teach narrow answer patterns, not flexible conversation. Include realistic user turns and assistant responses that explain, clarify, and maintain context.

## Quality checks before approval

1. Confirm the original source and exact license or written permission. Publicly viewable does not automatically mean reusable for model training.
2. Have a qualified adult review the permission scope and record evidence outside the public repository when it contains private details.
3. Remove personal data, private conversations, credentials, and material whose rights are unclear.
4. Remove duplicates, corrupted rows, empty turns, and conversations with inconsistent speaker roles.
5. Keep a separate held-out set of conversations that is never used for training.
6. Review samples across topic, language style, answer accuracy, tone, and safety. Do not approve a source just because its format is valid.
7. Register each source in the local dataset manifest. The training loader blocks sources that lack documented adult review and explicit model_training permission.

## Suggested first experiment

Start with a small, diverse, carefully reviewed set and inspect generated conversations. Increase data volume only after quality and permissions are verified. One million words is a useful project milestone, not a guarantee of conversational ability. Broad language pretraining supplies general language patterns; multi-turn supervised fine-tuning teaches GPIT how to respond to people. Both stages matter.
