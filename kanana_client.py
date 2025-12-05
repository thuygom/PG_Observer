from transformers import AutoTokenizer, AutoModelForCausalLM
import torch, os

MODEL = "kakaocorp/kanana-1.5-2.1b-instruct-2505"

tokenizer = AutoTokenizer.from_pretrained(
    MODEL,
    use_fast=True,   # ★ 반드시 fast
    token=os.getenv("hf_###################################")
)

model = AutoModelForCausalLM.from_pretrained(
    MODEL,
    torch_dtype=torch.float16,
    device_map="auto",
    token=os.getenv("hf_###################################")
)

def chat(msg):
    messages = [
        {"role": "system", "content": "너는 친절한 한국어 LLM이다."},
        {"role": "user", "content": msg}
    ]
    prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(prompt, return_tensors="pt").to("cuda")

    out = model.generate(**inputs, max_new_tokens=256, temperature=0.4)
    return tokenizer.decode(out[0], skip_special_tokens=True)

print(chat("로컬 테스트"))
