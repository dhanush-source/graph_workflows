import asyncio
from langchain_core.messages import HumanMessage
from langgraph.types import Command
from .recommendation import recommendation_graph
from .setup import DATABASE_URL
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver


async def main():
    async with AsyncPostgresSaver.from_conn_string(DATABASE_URL) as checkpointer:
        await checkpointer.setup()

        graph = recommendation_graph.compile(checkpointer=checkpointer)
        config = {"configurable": {"thread_id": "session-1"}}

        user_input = input("You: ")
        result = await graph.ainvoke(
            {"messages": [HumanMessage(content=user_input)]},
            config,
        )

        while True:
            snapshot = await graph.aget_state(config)
            if not snapshot.next:
                print("\n--- Recommendation ---")
                rec = result.get("recommendation")
                if rec:
                    print(f"\nQuick Analysis: {rec.quick_analysis.title}")
                    for item in rec.quick_analysis.items:
                        print(f"  - {item}")
                    print(f"\nFeatures Table: {rec.features_table.title}")
                    print(f"  {rec.features_table.headers}")
                    for row in rec.features_table.rows:
                        print(f"  {row}")
                    print("\nConsiderations:")
                    for c in rec.considerations:
                        print(f"  {c.title}:")
                        for item in c.items:
                            print(f"    - {item}")
                    print(f"\nConclusion: {rec.Conclusion}")
                break

            interrupt_value = snapshot.tasks[0].interrupts[0].value
            print(f"Bot: {interrupt_value}")
            user_input = input("You: ")

            result = await graph.ainvoke(
                Command(resume=user_input),
                config,
            )


if __name__ == "__main__":
    asyncio.run(main())
