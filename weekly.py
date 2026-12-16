import urllib.request as http, json
def model(prompt):
    data=dict(model="qwen2.5:3b",stream=False,format="json",prompt=prompt,options=dict(temperature=0,num_ctx=4096,num_predict=1000))
    return json.loads(json.load(http.urlopen("http://127.0.0.1:11434/api/generate",json.dumps(data).encode(),timeout=300))["response"])
if __name__=="__main__":
    print(model('Return JSON with zh, en, de translations of "Silicon carbide for electric vehicles"'))
