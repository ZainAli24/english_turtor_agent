from agents import Agent, Runner, RunConfig, set_tracing_disabled, AsyncOpenAI, OpenAIChatCompletionsModel
from agents.mcp import MCPServerStreamableHttpParams, MCPServerStreamableHttp
from dotenv import load_dotenv
import os, asyncio

load_dotenv()
set_tracing_disabled = False

os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY", "")

async def main():
    params = MCPServerStreamableHttpParams(url="http://localhost:8000/mcp/")
    async with MCPServerStreamableHttp(params=params, name="Zain_Server", cache_tools_list=True) as mcp_server1:
        
        # Get all prompts
        triage_prompt = await mcp_server1.get_prompt("triage_prompt")
        reading_prompt = await mcp_server1.get_prompt("reading_prompt")
        writing_prompt = await mcp_server1.get_prompt("writing_prompt")
        listening_prompt = await mcp_server1.get_prompt("listening_prompt")
        speaking_prompt = await mcp_server1.get_prompt("speaking_prompt")

        reading_assesment_prompt = await mcp_server1.get_prompt("reading_assessment_prompt")
        writing_assesment_prompt = await mcp_server1.get_prompt("writing_assessment_prompt")
        listening_assesment_prompt = await mcp_server1.get_prompt("listening_assessment_prompt")
        speaking_assesment_prompt = await mcp_server1.get_prompt("speaking_assessment_prompt")
        # print(speaking_prompt)

        reading_assesment_agent = Agent(
            name="Reading_Assessment_Agent",
            instructions=reading_assesment_prompt.messages[0].content.text,
            mcp_servers=[mcp_server1],
        )

        writing_assesment_agent = Agent(
            name="Writing_Assessment_Agent",
            instructions=writing_assesment_prompt.messages[0].content.text,
            mcp_servers=[mcp_server1],
        )


        listening_assesment_agent = Agent(
            name="Listening_Assessment_Agent",
            instructions=listening_assesment_prompt.messages[0].content.text,
            mcp_servers=[mcp_server1],
        )

        speaking_assesment_agent = Agent(
            name="Speaking_Assessment_Agent",
            instructions=speaking_assesment_prompt.messages[0].content.text,
            mcp_servers=[mcp_server1],
        )


        Reading_Agent = Agent(
            name="Reading_Agent",
            instructions=reading_prompt.messages[0].content.text,
            mcp_servers=[mcp_server1],
            tools=[reading_assesment_agent.as_tool(tool_name="Reading_Assessment_Agent", tool_description="Use this tool to assess reading skills")],
        )

        Writing_Agent = Agent(
            name="Writing_Agent",
            instructions=writing_prompt.messages[0].content.text,
            mcp_servers=[mcp_server1],
            tools=[writing_assesment_agent.as_tool(tool_name="Writing_Assessment_Agent", tool_description="Use this tool to assess writing skills")],
        )

        Listening_Agent = Agent(
            name="Listening_Agent",
            instructions=listening_prompt.messages[0].content.text,
            mcp_servers=[mcp_server1],
            tools=[listening_assesment_agent.as_tool(tool_name="Listening_Assessment_Agent", tool_description="Use this tool to assess listening skills")],
        )

        Speaking_Agent = Agent(
            name="Speaking_Agent",
            instructions=speaking_prompt.messages[0].content.text,
            mcp_servers=[mcp_server1],
            tools=[speaking_assesment_agent.as_tool(tool_name="Speaking_Assessment_Agent", tool_description="Use this tool to assess speaking skills")],
        )

       
        Triage_Agent = Agent(
            name="Triage_Agent",
            instructions=triage_prompt.messages[0].content.text,
            mcp_servers=[mcp_server1],
            handoffs=[Reading_Agent, Writing_Agent, Listening_Agent, Speaking_Agent],
        )

        

        # ✅ Runner
        
        result = await Runner.run(Triage_Agent, input="Hi, I want to improve my english")
        print("\n--- Runner Output ---")
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
