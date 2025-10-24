from practica import joc
from practica.estat import Estat


MOVIMENTS = {
    "N": (0, -1),
    "O": (-1, 0),
    "S": (0, 1),
    "E": (1, 0),
}


class Viatger(joc.Viatger):
    def __init__(self, *args, **kwargs):
        super(Viatger, self).__init__(*args, **kwargs)
        self.nom  # mantenim l'estil dels exemples

    def actua(self, percepcio: dict):
        return "ESPERAR", None


class AgentCercaAmplada(joc.Viatger):
    def __init__(self, nom="Agent BFS"):
        super().__init__(nom=nom)
        self.__pla = []
        self.pasos = 0
        self.cost_total = 0

    def actua(self, percepcio: dict):
        """ Cerca en amplada (Tema 2: cerca no informada). """
        if percepcio["TORN"] != self.nom:
            return "ESPERAR", None

        if self.__esta_al_desti(percepcio):
            return "ESPERAR", None

        if not self.__pla:
            self.__pla = self.__cerca_amplada(percepcio)

        if self.__pla:
            self.pasos += 1
            self.cost_total += 1
            direccio = self.__pla.pop(0)
            return "MOURE", direccio

        return "ESPERAR", None

    def __esta_al_desti(self, percepcio):
        return percepcio["AGENTS"][self.nom] == percepcio["DESTI"]

    def __pos_valida(self, posicio, parets, mida, ocupats):
        dins = 0 <= posicio[0] < mida[0] and 0 <= posicio[1] < mida[1]
        lliure = posicio not in parets and posicio not in ocupats
        return dins and lliure

    def __cerca_amplada(self, percepcio):
        origen = percepcio["AGENTS"][self.nom]
        desti = percepcio["DESTI"]
        parets = set(percepcio["PARETS"])
        ocupats = set(percepcio["AGENTS"].values())
        ocupats.discard(origen)

        frontera = [Estat(origen)]
        visitats = {origen}

        while frontera:
            node = frontera.pop(0)
            if node.posicio == desti:
                return node.reconstruir_cami()

            for direccio, moviment in MOVIMENTS.items():
                nova = (node.posicio[0] + moviment[0], node.posicio[1] + moviment[1])
                if self.__pos_valida(nova, parets, percepcio["MIDA"], ocupats) and nova not in visitats:
                    visitats.add(nova)
                    frontera.append(Estat(nova, node, direccio, node.cost + 1, node.profunditat + 1))

        return []


class AgentAEstrella(joc.Viatger):
    def __init__(self, nom="Agent A*"):
        super().__init__(nom=nom)
        self.__pla = []
        self.pasos = 0
        self.cost_total = 0

    def actua(self, percepcio: dict):
        """ Algorisme A* (Tema 3: cerca informada). """
        if percepcio["TORN"] != self.nom:
            return "ESPERAR", None

        if self.__esta_al_desti(percepcio):
            return "ESPERAR", None

        if not self.__pla:
            self.__pla = self.__a_estrella(percepcio)

        if self.__pla:
            self.pasos += 1
            self.cost_total += 1
            direccio = self.__pla.pop(0)
            return "MOURE", direccio

        return "ESPERAR", None

    def __esta_al_desti(self, percepcio):
        return percepcio["AGENTS"][self.nom] == percepcio["DESTI"]

    def __pos_valida(self, posicio, parets, mida, ocupats):
        dins = 0 <= posicio[0] < mida[0] and 0 <= posicio[1] < mida[1]
        lliure = posicio not in parets and posicio not in ocupats
        return dins and lliure

    def __heuristica(self, posicio, desti):
        return abs(posicio[0] - desti[0]) + abs(posicio[1] - desti[1])

    def __selecciona_minim(self, oberts, desti):
        index = 0
        minim = oberts[0]
        minim_valor = minim.cost + self.__heuristica(minim.posicio, desti)
        for idx in range(1, len(oberts)):
            estat = oberts[idx]
            valor = estat.cost + self.__heuristica(estat.posicio, desti)
            if valor < minim_valor:
                minim_valor = valor
                minim = estat
                index = idx
        return index, minim

    def __troba_estat(self, oberts, posicio):
        for estat in oberts:
            if estat.posicio == posicio:
                return estat
        return None

    def __a_estrella(self, percepcio):
        origen = percepcio["AGENTS"][self.nom]
        desti = percepcio["DESTI"]
        parets = set(percepcio["PARETS"])
        ocupats = set(percepcio["AGENTS"].values())
        ocupats.discard(origen)

        oberts = [Estat(origen)]
        tancats = set()

        while oberts:
            index, node = self.__selecciona_minim(oberts, desti)
            oberts.pop(index)

            if node.posicio == desti:
                return node.reconstruir_cami()

            tancats.add(node.posicio)

            for direccio, moviment in MOVIMENTS.items():
                nova = (node.posicio[0] + moviment[0], node.posicio[1] + moviment[1])
                if not self.__pos_valida(nova, parets, percepcio["MIDA"], ocupats):
                    continue
                if nova in tancats:
                    continue

                nou_cost = node.cost + 1
                estat_exist = self.__troba_estat(oberts, nova)

                if estat_exist is None:
                    nou_estat = Estat(nova, node, direccio, nou_cost, node.profunditat + 1)
                    oberts.append(nou_estat)
                elif nou_cost < estat_exist.cost:
                    estat_exist.pare = node
                    estat_exist.accio = direccio
                    estat_exist.cost = nou_cost
                    estat_exist.profunditat = node.profunditat + 1

        return []


class AgentMinimax(joc.Viatger):
    def __init__(self, nom="Agent Minimax", profunditat=3):
        super().__init__(nom=nom)
        self.profunditat_max = profunditat
        self.cost_total = 0
        self.pasos = 0
        self.__adversari = None

    def actua(self, percepcio: dict):
        """ Minimax amb poda alfa-beta (Tema 4: jocs adversarials). """
        if percepcio["TORN"] != self.nom:
            return "ESPERAR", None

        if self.__esta_al_desti(percepcio):
            return "ESPERAR", None

        if self.__adversari is None:
            self.__prepara_adversari(percepcio)

        millor = self.__millor_moviment(percepcio)
        if millor is None:
            return "ESPERAR", None

        self.pasos += 1
        self.cost_total += 1
        return "MOURE", millor

    def __esta_al_desti(self, percepcio):
        return percepcio["AGENTS"][self.nom] == percepcio["DESTI"]

    def __prepara_adversari(self, percepcio):
        for nom in percepcio["AGENTS"]:
            if nom != self.nom:
                self.__adversari = nom
                break

    def __avaluacio(self, posicions, desti):
        nostra = posicions[self.nom]
        rival = posicions[self.__adversari]
        dist_nostra = abs(nostra[0] - desti[0]) + abs(nostra[1] - desti[1])
        dist_rival = abs(rival[0] - desti[0]) + abs(rival[1] - desti[1])
        return dist_rival - dist_nostra

    def __casella_valida(self, posicio, parets, mida, ocupats):
        dins = 0 <= posicio[0] < mida[0] and 0 <= posicio[1] < mida[1]
        lliure = posicio not in parets and posicio not in ocupats
        return dins and lliure

    def __generar_moviments(self, nom_agent, posicions, parets, mida):
        origen = posicions[nom_agent]
        ocupats = set(posicions.values())
        ocupats.remove(origen)
        opcions = []
        for direccio, delta in MOVIMENTS.items():
            nova = (origen[0] + delta[0], origen[1] + delta[1])
            if self.__casella_valida(nova, parets, mida, ocupats):
                opcions.append((direccio, nova))
        return opcions

    def __minimax(self, parets, posicions, desti, mida, profunditat, torn_index, ordre_agents, alpha, beta):
        agent_actual = ordre_agents[torn_index]
        pos_actual = posicions[agent_actual]

        if pos_actual == desti:
            if agent_actual == self.nom:
                return 100 - (self.profunditat_max - profunditat)
            return -100 + (self.profunditat_max - profunditat)

        if profunditat == 0:
            return self.__avaluacio(posicions, desti)

        moviments = self.__generar_moviments(agent_actual, posicions, parets, mida)
        if not moviments:
            return self.__avaluacio(posicions, desti)

        proxim = (torn_index + 1) % len(ordre_agents)

        if agent_actual == self.nom:
            millor_valor = -9999
            for direccio, nova_pos in moviments:
                noves_parets = set(parets)
                noves_parets.add(pos_actual)
                noves_posicions = dict(posicions)
                noves_posicions[agent_actual] = nova_pos
                valor = self.__minimax(noves_parets, noves_posicions, desti, mida, profunditat - 1, proxim, ordre_agents, alpha, beta)
                if valor > millor_valor:
                    millor_valor = valor
                if valor > alpha:
                    alpha = valor
                if beta <= alpha:
                    break
            return millor_valor

        pitjor_valor = 9999
        for direccio, nova_pos in moviments:
            noves_parets = set(parets)
            noves_parets.add(pos_actual)
            noves_posicions = dict(posicions)
            noves_posicions[agent_actual] = nova_pos
            valor = self.__minimax(noves_parets, noves_posicions, desti, mida, profunditat - 1, proxim, ordre_agents, alpha, beta)
            if valor < pitjor_valor:
                pitjor_valor = valor
            if valor < beta:
                beta = valor
            if beta <= alpha:
                break
        return pitjor_valor

    def __millor_moviment(self, percepcio):
        parets = set(percepcio["PARETS"])
        posicions = dict(percepcio["AGENTS"])
        desti = percepcio["DESTI"]
        mida = percepcio["MIDA"]
        ordre_agents = list(percepcio["AGENTS"].keys())
        torn_index = ordre_agents.index(self.nom)

        moviments = self.__generar_moviments(self.nom, posicions, parets, mida)
        if not moviments:
            return None

        millor_valor = -9999
        millor_direccio = None

        for direccio, nova_pos in moviments:
            noves_parets = set(parets)
            noves_parets.add(posicions[self.nom])
            noves_posicions = dict(posicions)
            noves_posicions[self.nom] = nova_pos

            valor = self.__minimax(
                noves_parets,
                noves_posicions,
                desti,
                mida,
                self.profunditat_max - 1,
                (torn_index + 1) % len(ordre_agents),
                ordre_agents,
                -9999,
                9999,
            )

            if valor > millor_valor:
                millor_valor = valor
                millor_direccio = direccio

        return millor_direccio
