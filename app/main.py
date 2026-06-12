from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
# from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
# import torch

app = FastAPI()

# Allow your Angular frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load Gemma locally (Ensure you are logged into HF CLI if it's a gated model)
# MODEL_ID = "google/gemma-3-270m-it" 
# tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
# model = AutoModelForCausalLM.from_pretrained(
#     MODEL_ID, 
#     torch_dtype=torch.bfloat16, 
#     device_map="auto"
# )
# llm_pipeline = pipeline("text-generation", model=model, tokenizer=tokenizer)
@app.get('/health')
async def health_check():
    return {'message': 'success'}

# class QueryRequest(BaseModel):
#     question: string

# @app.post("/api/query")
# async def query_rag(request: QueryRequest):
#     # 1. Mocking the Vector DB lookup step from your POC:
#     # context = vector_db.similarity_search(request.question)
#     context = "Router-X interface GigabitEthernet0/0/1 uses IP 10.0.1.1/24 and has OSPF enabled."
    
#     # 2. Construct the Gemma Chat Prompt
#     messages = [
#         {"role": "user", "content": f"Context: {context}\n\nQuestion: {request.question}"}
#     ]
#     prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    
#     # 3. Generate Answer
#     outputs = llm_pipeline(prompt, max_new_tokens=256, do_sample=True, temperature=0.2)
#     generated_text = outputs[0]["generated_text"][len(prompt):]
    
#     return {"answer": generated_text}


