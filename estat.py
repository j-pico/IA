class Estat:
    """Node de cerca amb parets dinàmiques (Tema 2)."""

    def __init__(self, posicio, pare=None, accio=None, cost=0, profunditat=0, parets=None):
        self.posicio = posicio
        self.pare = pare
        self.accio = accio
        self.cost = cost
        self.profunditat = profunditat
        self.parets = parets if parets is not None else frozenset()

    def reconstruir_cami(self):
        cami = []
        actual = self
        while actual.pare is not None:
            cami.append(actual.accio)
            actual = actual.pare
        cami.reverse()
        return cami

    def __eq__(self, other):
        if not isinstance(other, Estat):
            return False
        return self.posicio == other.posicio and self.parets == other.parets

    def __hash__(self):
        return hash((self.posicio, self.parets))
