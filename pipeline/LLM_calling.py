from groq import Groq
import os
from dotenv import load_dotenv
from pipeline.Retreival import Retrieve_context


load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
#NO NEED OF STREAMING AS THE OUTPUT WILL BE ON A FRONTEND, NOT SURE IF I HAVE TO STREAM HERE TO GET STREAMING RESPONSE OR ON  FRONTEND FILE
#ALLOW TOOL CALLING, JUST GIVE A MESSAGE THAT THE GIVEN DOC DOES NOT HAVE THE ANSWER AND THE WEB WAS SEARCHED----------left for v2


#get context
def get_answer(Question:str, contxt:str):
    

    chat_completion = client.chat.completions.create(
        messages=[
            # Set an optional system message. This sets the behavior of the
            # assistant and can be used to provide specific instructions for
            # how it should behave throughout the conversation.
            {
                "role": "system",
                "content": (
                            "Answer using only the provided context. If the context does not contain "
                            "the answer, say that the document doesn't have information to answer this "
                            "question — do not use outside knowledge."
                )

            },
            # Set a user message for the assistant to respond to.
            {
                "role": "user",
                "content": f"Context: {contxt}\n\nQuestion: {Question}",
            }
        ],

        # The language model which will generate the completion.
        model="openai/gpt-oss-120b"
    )

    # Print the completion returned by the LLM.
    answer=chat_completion.choices[0].message.content
    return answer

#----------------TESTING----------------
if __name__=="__main__":
    get_answer("Define the term Enviornmental management")
