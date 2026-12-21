from functools import lru_cache
from langchain_aws import ChatBedrockConverse
from langchain_core.messages import SystemMessage, HumanMessage
from app.config import settings
from app.services.aws_client import bedrock_runtime_client


@lru_cache(maxsize=1)
def chat_model():
    return ChatBedrockConverse(
        model=settings.bedrock_chat_model, client=bedrock_runtime_client(),
        region_name=settings.aws_region, model_kwargs={'temperature':0}
        )

def response(system, question):
    output = chat_model().invoke([SystemMessage(content=system), HumanMessage(content=question)])
    if isinstance(output, str):
        return output
    if isinstance(output, list):
        return ' '.join(x.get('text', '') for x in output if isinstance(x, dict)).strip()
    return str(output)