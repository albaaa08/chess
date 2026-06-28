import asyncio
print("DEBUT main.py")

from game.game import Game
print("Import Game reussi")

async def main():
    print("Entree dans main()")
    game = Game()
    print("Game() cree avec succes")
    await game.run()
    print("game.run() termine")

asyncio.run(main())
print("FIN du script")