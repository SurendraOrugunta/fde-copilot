with open("help_doc.txt") as f:          # open the file
    text = f.read()                      # read all the text into one string

chunks = text.split("\n\n")               # 1: split at each empty line

print("Number of chunks:", len(chunks))          # 2: how many chunks?

for i, chunk in enumerate(chunks):       # enumerate gives the position + the chunk
    print(i, "|", chunk[:50])            # print only the first 50 characters