from enum import Enum

#TODO: FS replace with dynamic module loading
# use importlib.util
# generate enum dynamically from folders present
class EdgeMatchingAlgorithm(Enum):
    BITMAP = "BITMAP"
    NEAREST_NEIGHBOR = "NEAREST_NEIGHBOR"
    
# Extend EdgeMatchingAlgorithm with the ALL option for parsing
ParserEdgeMatching = Enum(
    "ParserEdgeMatching",
    {**{member.name: member.value for member in EdgeMatchingAlgorithm}, "ALL": "ALL"}
)

class EdgeMatcher:
    def __init__(self, chosen_algs: list(ParserEdgeMatching)):
        if ParserEdgeMatching.ALL in chosen_algs:
            chosen_algs = [ opt.value for opt in EdgeMatchingAlgorithm ]

        self.egde_matchers = [ alg for alg in chosen_algs ]
