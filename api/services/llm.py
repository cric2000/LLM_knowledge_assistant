import os
from django.conf import settings
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

class LLMService:
    _llm = None

    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.model = "llama-3.3-70b-versatile"
        if LLMService._llm is None:
            LLMService._llm = ChatGroq(
                groq_api_key=self.api_key,
                model_name=self.model,
                temperature=0,
            )
        self.llm = LLMService._llm

    def generate_answer(self, question, context_chunks):
        """Generates an answer based on the provided context chunks."""
        context_text = "\n\n".join([chunk.page_content for chunk in context_chunks])
        
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", """You are a helpful Knowledge Assistant. Use the following pieces of retrieved context to answer the user's question. 
            
            RULES:
            1. If the question is a greeting (like 'hi', 'hello') or a closing (like 'bye', 'thanks'), respond politely and do NOT start your response with [SOURCE_USED].
            2. If you answer the question using the provided context, start your response with "[SOURCE_USED]".
            3. If you don't know the answer based on the context, just say that you don't know, and do NOT start your response with [SOURCE_USED].
            4. Keep the answer concise and relevant. 
            5. Limit hallucination by ensuring ONLY retrieved context is used for factual questions.
            
            Context:
            {context}"""),
            ("human", "{question}"),
        ])

        chain = prompt_template | self.llm | StrOutputParser()
        
        if not context_chunks:
            # For empty context, still allow general conversation but no sources
            answer = chain.invoke({"context": "No context available.", "question": question})
            return answer.replace("[SOURCE_USED]", "").strip(), []

        answer = chain.invoke({
            "context": context_text,
            "question": question
        })
        
        # Check if the LLM marked the answer as using context
        is_context_used = "[SOURCE_USED]" in answer
        final_answer = answer.replace("[SOURCE_USED]", "").strip()

        # If context wasn't used (greeting, "I don't know", etc.), return no sources
        if not is_context_used:
            return final_answer, []

        source_details = []
        for chunk in context_chunks:
            source_file = chunk.metadata.get('source_file', 'unknown')
            page = chunk.metadata.get('page', None)
            detail = f"{source_file}" + (f" - Page {page+1}" if page is not None else "")
            if detail not in source_details:
                source_details.append(detail)

        return final_answer, source_details
