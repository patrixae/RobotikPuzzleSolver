import math
import torch
import numpy as np
import matplotlib.pyplot as plt
import torch.nn.functional as F
from torch import Tensor

from puzzle_solver.edge_matcher.edge_match_matrix import EdgeMatchMatrix
from puzzle_solver.model.edge import EdgeType

SOLVE_ITERATIONS = 2500
ORIENT_ITERATIONS = 100

class GradientSolver:
    def solve(self, emm: EdgeMatchMatrix):
        piece_match, piece_by_index = self.to_piece_match(emm)

        piece_count = len(piece_by_index)
        influence = torch.pow(torch.from_numpy(piece_match), 10)
        positions = self.get_initial_positions(piece_count, influence)
        optimizer = torch.optim.Adam([positions], lr=.2)

        for i in range(SOLVE_ITERATIONS):
            optimizer.zero_grad()
            distance_error = self.distances_error(positions, influence, use_attraction=True)
            err_not_on_int = (positions - positions.round())*0.1
            loss = distance_error.abs().sum() + err_not_on_int.abs().sum()
            loss.backward()
            optimizer.step()
            if i%100==0:
                self.squeeze(positions)
                self.plt(f"solved{i}.png", positions, piece_by_index, distance_error)
        #self.orient(positions, piece_by_index) todo js delete code
        

    def plt(self,name: str, positions: Tensor, piece_by_index: list[str], distance_error: Tensor):
        plt.clf()
        self.plt_positions(positions, piece_by_index)
        self.plt_attractions(positions, distance_error)
        #self.plt_gradients(positions)
        plt.savefig(f"tmp/{name}")

    def plt_positions(self, positions: torch.Tensor, piece_by_index: list[str]):
        solved_positions = positions.detach().numpy()
        plt.scatter(solved_positions[:,0], solved_positions[:,1])
        for i, [x,y] in enumerate(solved_positions):
            plt.text(x, y, piece_by_index[i])
    
    def plt_attractions(self, poses: torch.Tensor, attraction: torch.Tensor):
        positions = poses.detach().numpy()
        max_val = max(abs(attraction.min().item()), attraction.max().item()) + 0.00000001
        for i, row in enumerate(attraction):
            for j, v in enumerate(row):
                color = f"#ff0000{int((v/-max_val) * 255):02x}" if v<0 else f"#0000ff{int((v/max_val) * 255):02x}"
                plt.plot([positions[i][0], positions[j][0]],[positions[i][1], positions[j][1]], c=color)
    
    def plt_gradients(self, positions: torch.Tensor):
            grads = positions.grad.detach().numpy() #type: ignore
            poses = positions.detach().numpy()
            for pos, grad in zip(poses, grads):
                plt.arrow(pos[0], pos[1], grad[0]*0.05, grad[1]*0.05, head_width=0.05, color='green')

    def get_initial_positions(self, piece_count: int, influence: torch.Tensor)-> torch.Tensor:
        '''
        places the pieces in a 1x1 grid as an approximate square
        '''
        influence.sum(dim=1)
        side_len = math.floor(math.sqrt(piece_count))
        initial_positions = [[1 + (i % side_len), 1 + (i // side_len)] for i in range(piece_count)]
        return torch.tensor(initial_positions, requires_grad=True, dtype=torch.float32)


    def to_piece_match(self, emm: EdgeMatchMatrix)->tuple[np.ndarray, list[str]]:
        index_by_piece_id: dict[str, int] = {}
        index = 0
        piece_id_by_index: list[str] = []
        for meta in emm.meta_data_by_index:
            if meta.piece_id not in index_by_piece_id:
                index_by_piece_id[meta.piece_id] = index
                piece_id_by_index.append(meta.piece_id)
                index+=1
        
        piece_count = len(piece_id_by_index)
        distances = np.zeros((piece_count, piece_count))
        for i, row in enumerate(emm.matrix):
            for j, match in enumerate(row):
                if emm.meta_data_by_index[i].edge.type == EdgeType.OUTER or emm.meta_data_by_index[j].edge.type == EdgeType.OUTER:
                    continue
                i_piece = emm.meta_data_by_index[i].piece_id
                j_piece = emm.meta_data_by_index[j].piece_id
                i_piece_idx = index_by_piece_id[i_piece]
                j_piece_idx = index_by_piece_id[j_piece]
                distances[i_piece_idx][j_piece_idx] = max(distances[i_piece_idx][j_piece_idx], match)
        return distances, piece_id_by_index
    
    def orient(self, positions: Tensor, piece_by_index: list[str]):
        self.reorient(positions)
        optimizer = torch.optim.Adam([positions], lr=.1)
        influence = torch.ones_like(positions)
        for i in range(ORIENT_ITERATIONS):
            optimizer.zero_grad()
            distance_error = self.distances_error(positions, influence, use_attraction=False)
            err_not_on_int = (positions - positions.round())*0.05
            rectangle_error = self.rectangle_error(positions)
            loss = distance_error.abs().sum() + rectangle_error.abs().sum() + err_not_on_int.abs().sum()
            loss.backward()
            optimizer.step()
            self.plt(f"orient{i}.png", positions, piece_by_index, distance_error)

    def reorient(self, positions: torch.Tensor):
        with torch.no_grad():
            positions -= positions.mean(dim=0, keepdim=True)
            cov = positions.T @ positions / (positions.shape[0] - 1)
            eigvals, eigvecs = torch.linalg.eigh(cov)
            order = torch.argsort(eigvals, descending=True)
            eigvecs = eigvecs[:, order]
            rotation_matrix = eigvecs.T
            positions[:] = positions @ rotation_matrix
            if eigvecs[0, 0] < 0:
                positions[:, 0] *= -1
            #positions -= positions.min(dim=0, keepdim=True).values
    
    def distances_error(self, positions: Tensor, influence: Tensor, use_attraction: bool) -> Tensor:
        diff = positions.unsqueeze(1) - positions.unsqueeze(0)
        distances = torch.linalg.vector_norm(diff, dim=2)

        repulsion = 1 / (distances + 0.0000000001)
        if use_attraction:
            attraction = -torch.pow(3*(distances-1), 2)*influence
        else:
            attraction = torch.zeros_like(distances)

        return torch.where(
            torch.logical_and(
                torch.logical_not(torch.eye(positions.shape[0], dtype=torch.bool)),
                distances < 1
            ),
            repulsion,
            attraction
        )
    
    def rectangle_error(self, positions: Tensor)->Tensor:
        centered = positions - positions.mean(dim=0)
        cov = centered.T @ centered / positions.shape[0]
        off_diag_penalty = cov[0, 1].abs() + cov[1, 0].abs()
        return off_diag_penalty + (centered)
    
    def squeeze(self, positions: Tensor):
        with torch.no_grad():
            positions.mul_(.2)


def rotation_matrix_z(theta: torch.Tensor):
    c = torch.cos(theta)
    s = torch.sin(theta)
    R = torch.tensor([
        [c, -s],
        [s,  c],
    ], dtype=torch.float32, device=theta.device)
    return R

def rotate_gradient(grad: torch.Tensor, center: torch.Tensor):
    R = rotation_matrix_z(torch.tensor(math.pi/3))
    return ((grad - center) @ R.T) + center
