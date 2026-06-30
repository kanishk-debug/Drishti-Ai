import fitz

def extract_pages(pdf_path):
    doc=fitz.open(pdf_path)
    pages=[]

    for i, page in enumerate(doc):
        text=page.get_text()

        if text.strip(): # its true if page isnt empty and if empty then skips and also page number is counted by enumerate
            pages.append({
                'page': i+1, # just bcoz to make it human readable page number
                'text': text
            })

    return pages 

# Now we have a clean list of pages, but pages are too big for an AI brain to search through directly. We must slice them up

def chunk_pages(pages, chunk_size=400, overlap=50):
    chunks=[]

    for p in pages:
        words = p['text'].split()
        start=0

        while start < len(words):
            end = start + chunk_size
            chunk_text =' '.join(words[start:end])

            chunks.append({
                'chunk_id' : len(chunks),
                'page': p['page'],
                'text': chunk_text
            })
            start += chunk_size - overlap
    return chunks   

if __name__ == "__main__":
    #we write this when we are writing a file that contains tools/functions we might want to import into another project later
    #. Any code put inside this block will ONLY execute if I ran the file directly. because we dont want other file to print these statements when they import this file. 

    #"Only run these print statements if I clicked 'Run' on THIS specific file. If someone is just importing my tools(i.e. using other file to call some values from here), keep this gate locked and stay completely silent   that means not just start throwing print statements but also dont run any code that is not a function definition"
    pages=extract_pages('cessna172.pdf')
    print(f"Extracted {len(pages)} pages")
    chunks=chunk_pages(pages)
    print(f'Total chunks created: {len(chunks)}')
    
    print('\n--- Sample chunk ---')
    print(f'Chunk ID: {chunks[100]["chunk_id"]}')
    print(f'Page number: {chunks[100]["page"]}')
    print(f'Text preview: {chunks[100]["text"][:300]}') 



