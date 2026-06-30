from sentence_transformers import SentenceTransformer
import numpy as np

model=SentenceTransformer('all-MiniLM-L6-v2')

s1 = 'Torque the bolt to 120 Nm'
s2 = 'Tighten the fastener to specified torque'
s3 = 'The weather is nice today'
e1=model.encode(s1)
e2=model.encode(s2)
e3=model.encode(s3)

def cosine(a,b):
    return np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b))

print(cosine(e1,e2))
print(cosine(e1,e3))
print(cosine(e2,e3))