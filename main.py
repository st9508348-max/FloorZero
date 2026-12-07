import asyncio

from game import FloorZeroGame


async def main():
	await FloorZeroGame().run()


asyncio.run(main())
