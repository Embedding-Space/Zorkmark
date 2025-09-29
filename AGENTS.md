# Project Zorkmark

Can an LLM solve the classic 1980 interactive fiction game Zork I: The Great Underground Empire? Let's find out.

## The Basic Outline

- Python with uv
- PyFrotz
- PydanticAI

## Flow Through the Program

1. Start up, getting OpenRouter API key from .env
2. Assemble context out of a system prompt and `zork1.md`.
3. Start game, get initial output ("West of House…")
4. Prompt model with context + initial output
5. Begin loop
    1. Model gets to think or whatever, then outputs game command
    2. Pass command to game, get output back
    3. Pass output from game back to model as prompt
6. End loop

Break out of loop if … hmm. If what? Maybe for now we don't break out at all and just let it run, just to get to a sort of "MVP" of Zorkmark.

## Success Criteria

None, really. I don't expect this to work, just to be fun for a while to tinker with. However,

- Model successfully opens mailbox 🎉
- Model successfully enters house 🎉🎉
- Model finds and collects a treasure 🎉🎉🎉
- Model scores a point 🎈👯‍♀️🥳