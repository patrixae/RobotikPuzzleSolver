import numpy as np
from copy import deepcopy
from dataclasses import dataclass
from puzzle_solver.model import Puzzle, PuzzlePiece
from puzzle_solver.piece_matcher.mock_piece_matcher import compute_match_matrix

@dataclass
class LikelyMatch:
    '''
    for every puzzle piece a in a puzzle there is between one and two puzzle pieces
    that shares exactly two pieces with piece a.
    
    to find these pairs, we can multiply every combination of a match matrix
    and then check for which two pieces the best two matches are the highest.
    '''
    index_a: str
    index_b: str
    score: float

    connecting_a: str
    connecting_b: str

    def __str__(self) -> str:
        return f"{self.index_a}/{self.index_b} via {self.connecting_a}/{self.connecting_b}"
    
    def __repr__(self) -> str:
        return str(self)
    
    def get_connecting_set(self):
        return frozenset([self.connecting_a, self.connecting_b])
    
    def get_match_set(self):
        return frozenset([self.index_a, self.index_b])

    def contains(self, *keys: str):
        return all([key in (self.index_a, self.index_b, self.connecting_a, self.connecting_b) for key in keys])

    def get_counter_piece(self, piece: str)->str:
        match piece:
            case self.index_a:
                return self.index_b
            case self.index_b:
                return self.index_a
            case self.connecting_a:
                return self.connecting_b
            case self.connecting_b:
                return self.connecting_a
            case _:
                raise Exception(f"failed to find counterpart for ${piece} in {self}")        
        

class BeliefSolver:
    def __init__(self, puzzle: Puzzle) -> None:
       self.pieces = puzzle.pieces
       self.pieces_by_id = {piece.id: piece for piece in self.pieces}
       
       self.piece_ids_by_index = {i: piece.id for i, piece in enumerate(self.pieces)}
       edges = [edge for piece in self.pieces for edge in piece.edges]
       self.edge_indices_by_id = {edge.id: i for i, edge in enumerate(edges)}
       self.piece_by_edge_id = {edge.id: piece for piece in self.pieces for edge in piece.edges }

       self.edge_match_matrix = compute_match_matrix(edges)
       self.piece_match_matrix = self.compute_piece_match_matrix()
       self.likely_matches = self.build_likely_matches()
       self.prune_likely_matches()
       self.likely_matches.sort(key=lambda x: x.score, reverse=True)

    def build_puzzle(self)->list[list[PuzzlePiece]]:
        best_match = self.likely_matches[0]
        solved = self.orient_starting_pieces(best_match.index_a, best_match.connecting_a)
        self.build_on_top(solved)
        return solved
    
    def build_on_top(self, solved: list[list[PuzzlePiece]]):
        next_row = []
        for i in range(1, len(solved[0])):
            left_piece = solved[0][i-1]
            right_piece = solved[0][i]
            match = self.get_match_for(left_piece.id, right_piece.id)
            top_left, top_right = self.fit_on_top(left_piece, right_piece, match)
            if i == 1:
                next_row += [top_left, top_right]
            else:
                # todo js insert check if the previously added piece matches
                next_row.append(top_right)
        solved.insert(0, next_row)

    def fit_on_top(self, left_piece: PuzzlePiece, right_piece: PuzzlePiece, match: LikelyMatch)->tuple[PuzzlePiece, PuzzlePiece]:
        # todo js assert that the edges match...
        top_left_piece = deepcopy(self.pieces_by_id[match.get_counter_piece(right_piece.id)])
        top_right_piece = deepcopy(self.pieces_by_id[match.get_counter_piece(left_piece.id)])
        self.orient_on_top_of(top_left_piece, left_piece)
        self.orient_on_top_of(top_right_piece, right_piece)
        return top_left_piece, top_right_piece

    def orient_on_top_of(self, to_orient: PuzzlePiece, fixed: PuzzlePiece):
        orientation = 0
        best_match = 0
        for i, edge in enumerate(to_orient.edges):
            current_match = self.get_edge_match(fixed.top_edge.id, edge.id)
            if current_match > best_match:
                best_match = current_match
                orientation = i
        to_orient.rotate_n_times(orientation)

    def get_match_for(self, *keys: str)->LikelyMatch:
        # todo js there might me more than one such a match
        matches = [match for match in self.likely_matches if match.contains(*keys)]
        assert len(matches) >= 1, f"expected there to be at least one match that fits"
        matches.sort(key=lambda x: x.score, reverse=True)
        return matches[0]

    def compute_piece_match_matrix(self)->np.ndarray:
        mm: list[list[float]] = []
        for i, from_piece in enumerate(self.pieces):
            row = []
            for j, to_piece in enumerate(self.pieces):
                if i == j:
                    row.append(0)
                    continue
                edge_matches = [self.get_edge_match(from_edge.id, to_edge.id) for from_edge in from_piece.edges for to_edge in to_piece.edges]
                best_match = max(edge_matches)
                row.append(best_match)
            mm.append(row)
        return np.array(mm)

    def build_likely_matches(self):
        pairs: list[list[LikelyMatch]] = []
        for i, a in enumerate(self.piece_match_matrix):
            top_pairs = []
            for j in range(i + 1, len(self.piece_match_matrix)):
                b = self.piece_match_matrix[j]
                multiplied = a*b
                top_two_indices = np.argsort(multiplied)[-2:]
                top_two = multiplied[top_two_indices]
                score = np.sum(top_two)

                match = LikelyMatch(
                    self.get_piece_id(i),
                    self.get_piece_id(j),
                    score,
                    self.get_piece_id(top_two_indices[0]),
                    self.get_piece_id(top_two_indices[1])
                )
                top_pairs.append(match)
                top_pairs.sort(key=lambda x: x.score, reverse=True)
                top_pairs = top_pairs[:2]
            pairs.append(top_pairs)
            # todo js one could check if the edge edge orientation would work ie if edge 1 of piece a was the most likely to match edge 1
            # of piece b edge 2 will match edge 1 of piece c and so forth or if in that 4 piece combination there is a contradiction...
        return [match for row in pairs for match in row]

    def prune_likely_matches(self):
        """
        remove any match a for which no other match b that is connected by the match in a
        """
        connecting_sets = {match.get_connecting_set() for match in self.likely_matches}
        self.likely_matches = [match for match in self.likely_matches if match.get_match_set() in connecting_sets]

    def get_piece_id(self, index: int) -> str:
        return self.piece_ids_by_index[index]

    def get_edge_match(self, from_edge: str, to_edge:str)->float:
        from_i = self.edge_indices_by_id[from_edge]
        to_i = self.edge_indices_by_id[to_edge]
        return self.edge_match_matrix[from_i][to_i]
    
    def orient_starting_pieces(self, piece_id_a: str, piece_id_b: str)->list[list[PuzzlePiece]]:
        piece_a = deepcopy(self.pieces_by_id[piece_id_a])
        piece_b = deepcopy(self.pieces_by_id[piece_id_b])

        orientation_a = 0
        orientation_b = 0
        best_match = 0
        for i, edge_a in enumerate(piece_a.edges):
            for j, edge_b in enumerate(piece_b.edges):
                current_edge_match = self.get_edge_match(edge_a.id, edge_b.id)
                if current_edge_match > best_match:
                    best_match = current_edge_match
                    orientation_a = i
                    orientation_b = j
        piece_a.rotate_n_times(orientation_a)
        piece_b.rotate_n_times(orientation_b)
        return [[piece_a, piece_b]]
