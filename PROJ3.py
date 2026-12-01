import requests
from langchain_groq import ChatGroq
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.embeddings import JinaEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.messages import AIMessage,HumanMessage,SystemMessage
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


load_dotenv()

app=FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)



model=ChatGroq(model="openai/gpt-oss-20b")
splitter=RecursiveCharacterTextSplitter(chunk_size=800,
                                            chunk_overlap=150)
model2=JinaEmbeddings(model="jina-embeddings-v3")




def get_repo(user:str,repo:str):
    url=f"https://api.github.com/repos/{user}/{repo}/contents/"

    result=requests.get(url=url)
    lst={}
    for i in result.json():
        if i['type']!="file":
            continue
        if(i['name'].endswith('ipynb') or i['name'].endswith('md') or i['name'].endswith('py') or i['name'].endswith('txt')):
            result2=requests.get(i['download_url'])
            lst[i['name']]=result2.text
    return lst

retrivers={}

@app.post("/retrivel")
def retrivel(user:str,repo:str):
    dictionary=get_repo(user,repo)

    docs=[]

    for name in dictionary:
        chunks=splitter.split_text(dictionary[name])
        for i in chunks:
            document=Document(page_content=i,
                                metadata={
                                    "filename":name
                                })
            docs.append(document)


    vector_store=Chroma(
        embedding_function=model2,
        collection_name=f"{user}-{repo}",
        persist_directory="./chroma_db"
    )
    vector_store.delete_collection()

    vector_store=Chroma(embedding_function=model2,
                        collection_name=f"{user}-{repo}"
                        ,persist_directory="./chroma_db")


    vector_store.add_documents(docs)

    retriver=vector_store.as_retriever(search_kwargs={"k":10})
    retrivers[f"{user}-{repo}"]=retriver
    return {"message":"success"}
    


@app.post("/chat")
def chat(user:str,repo:str,query:str):
    context=retrivers[f"{user}-{repo}"].invoke(query)

    context_str=""

    for i in context:
        context_str+=f"""content: {i.page_content} and filename: {i.metadata}\n"""

    message=[SystemMessage(content="You are an expert AI codebase assistant." \
    " Answer questions accurately using the provided repository context." \
    " Never fabricate information. " \
    "If the context is insufficient, clearly say so. " \
    "Keep answers concise and mention relevant source files.")]




    message.append(HumanMessage(content=f'''
    

    Context:
    {context_str}

    Question:
    {query}'''

    ))

    response=model.invoke(message)
    message.append(AIMessage(content=response.content))
    return {"answer":response.content}