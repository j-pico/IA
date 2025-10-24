from practica import agent, joc


def main():
    """Configura l'escenari segons l'apartat que vulguis provar."""

    # Tema 2: cerca no informada (BFS amb bot) sobre 10x10
    # agents = [agent.AgentCercaAmplada("Agent BFS")]
    # mida = (10, 10)

    # Tema 3: cerca informada (A*) sobre 10x10
    # agents = [agent.AgentAEstrella("Agent A*")]
    # mida = (10, 10)

    # Tema 4: duel adversarial Minimax vs Minimax sobre 5x5
    agents = [
        agent.AgentMinimax("Agent Minimax", profunditat=3),
        agent.AgentMinimax("Agent Adversari", profunditat=3),
    ]
    mida = (5, 5)

    lab = joc.Laberint(agents, mida_taulell=mida)
    lab.comencar()


if __name__ == "__main__":
    main()
