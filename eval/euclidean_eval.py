import json
import time
import numpy as np
import matplotlib.pyplot as plt
from typing import List, Dict

from puzzle_solver.edge_matcher.euclidean.edge_matcher import MaxPointDistanceEdgeMatcher
from puzzle_solver.model.edge import Edge, EdgeType
from puzzle_solver.model.point import Point

class PuzzleSolver:
    """Main class for puzzle solving that utilizes processed edges from EdgeMatcher"""
    
    def __init__(self, puzzle_pieces_data: List[Dict], threshold: float = 0.90, debug: bool = True):
        """Initialize the puzzle solver with piece data and matching threshold"""
        self.puzzle_pieces = puzzle_pieces_data
        self.threshold = threshold
        self.all_edges = []
        self.male_edges = []
        self.female_edges = []
        self.outer_edges = []
        self.all_comparisons = []
        self.matches = []
        self.all_similarities = []
        self.matcher = None
        self.debug = debug
        # Store processed edge data for consistency
        self.processed_edges = {}  # Maps edge_id -> processed numpy array
        
        print(f"Initializing puzzle solver with {len(puzzle_pieces_data)} pieces")
        print(f"Using similarity threshold: {threshold}")
    
    def process_edge_points(self, edge_data):
        """Extract points from edge data"""
        return [Point(float(p["x"]), float(p["y"])) 
                for p in edge_data["control_points"] 
                if "x" in p and "y" in p]
    
    def load_edges(self):
        """Extract and categorize edges from puzzle pieces, using the Edge class"""
        print("Loading and categorizing edges from puzzle pieces...")
        
        for piece in self.puzzle_pieces:
            piece_id = piece["id"]
            
            for edge_data in piece["geometry"]["contour"]:
                edge_id = edge_data["edge_id"]
                # Get points using the existing function
                points = self.process_edge_points(edge_data)
                
                # Create edge with unique ID using the Edge class directly
                unique_id = f"piece{piece_id}_{edge_id}"
                # Let the Edge class determine edge type
                edge = Edge(points, unique_id, piece_id)
                self.all_edges.append(edge)
                
                # Categorize by type - the Edge class already determined this
                if edge.type == EdgeType.MALE:
                    self.male_edges.append((piece_id, edge, edge_id))
                elif edge.type == EdgeType.FEMALE:
                    self.female_edges.append((piece_id, edge, edge_id))
                elif edge.type == EdgeType.OUTER:
                    self.outer_edges.append((piece_id, edge, edge_id))
        
        print(f"Loaded {len(self.all_edges)} edges: {len(self.male_edges)} male, "
              f"{len(self.female_edges)} female, {len(self.outer_edges)} outer")
    
    def initialize_matcher(self):
        """Initialize the edge matcher and extract processed edges"""
        print("Initializing edge matcher...")
        start_time = time.time()
        
        # Use the MaxPointDistanceEdgeMatcher class with all edges
        self.matcher = MaxPointDistanceEdgeMatcher(self.all_edges)
        
        # Extract processed edges from matcher for consistency
        self._extract_processed_edges()
        
        init_time = time.time() - start_time
        print(f"Matcher initialization took {init_time:.2f} seconds")
        print(f"Using decay factor: {self.matcher.decay_factor:.6f}")
        print(f"Interpolation point count: {self.matcher.interpolation_point_count}")
    
    def _extract_processed_edges(self):
        """Extract processed edge arrays from matcher for consistent analysis"""
        print("Extracting processed edges for analysis...")
        
        for edge in self.all_edges:
            # Get the interpolated edge array from matcher
            processed_array = self.matcher._get_edge_array(edge)
            self.processed_edges[edge.id] = processed_array
            
        print(f"Cached {len(self.processed_edges)} processed edge arrays")
    
    def get_processed_edge_pair(self, edge1: Edge, edge2: Edge):
        """Get the same processed edge pair used by matcher for comparison"""
        if edge1.type == EdgeType.MALE and edge2.type == EdgeType.FEMALE:
            male_edge, female_edge = edge1, edge2
        elif edge2.type == EdgeType.MALE and edge1.type == EdgeType.FEMALE:
            male_edge, female_edge = edge2, edge1
        else:
            return None, None, False
        
        # Get processed arrays (same as matcher uses)
        male_points_raw = self.processed_edges[male_edge.id]
        female_points_raw = self.processed_edges[female_edge.id]
        
        # Apply same normalization as matcher
        male_points = self.matcher._normalize_for_matching(male_points_raw)
        female_points = self.matcher._normalize_for_matching(female_points_raw)
        
        return male_points, female_points, True
    
    def find_matches(self):
        """Find matching edges between puzzle pieces using the matcher"""
        print("Starting edge matching process...")
        start_time = time.time()

        # Lists to store results
        self.matches = []
        self.all_comparisons = []
        self.all_similarities = [] 
        total_comparisons = 0
        
        for male_piece_id, male_edge, male_edge_id in self.male_edges:
            for female_piece_id, female_edge, female_edge_id in self.female_edges:
                # Skip self-comparison within the same piece
                if male_piece_id == female_piece_id:
                    continue
                
                # Calculate similarity between the edges
                similarity = self.matcher.match(male_edge, female_edge)
                
                # Store all comparison results for statistics
                comparison = {
                    'piece1_id': male_piece_id,
                    'piece2_id': female_piece_id, 
                    'piece1_edge': male_edge_id,
                    'piece2_edge': female_edge_id,
                    'similarity': similarity,
                    'male_edge_obj': male_edge,  # Store edge objects for processed access
                    'female_edge_obj': female_edge
                }
                self.all_comparisons.append(comparison)
                self.all_similarities.append(similarity)
                
                total_comparisons += 1
                
                # If similarity exceeds threshold, add to matches
                if similarity >= self.threshold:
                    self.matches.append(comparison)
        
        # Calculate statistics
        match_time = time.time() - start_time
        avg_similarity = np.mean(self.all_similarities) if self.all_similarities else 0
        max_similarity = np.max(self.all_similarities) if self.all_similarities else 0
        
        print(f"Matching completed in {match_time:.2f} seconds")
        print(f"Tested {total_comparisons} edge pairs")
        print(f"Match statistics: Avg similarity={avg_similarity:.4f}, Max similarity={max_similarity:.4f}")
        print(f"Found {len(self.matches)} matches above threshold {self.threshold}")
            
        # If no matches found, use top scoring pairs
        if not self.matches:
            print("\nNo matches above threshold. Finding top scoring pairs instead...")
            self._find_top_matches()
    
    def _find_top_matches(self, top_n=10):
        """Find top N matching pairs regardless of threshold"""
        # Sort by similarity (highest first)
        sorted_comparisons = sorted(self.all_comparisons, key=lambda x: x['similarity'], reverse=True)
        self.matches = sorted_comparisons[:top_n]
        
        # Print top matches
        for idx, match in enumerate(self.matches):
            print(f"Top {idx+1}: {match['piece1_id']}-{match['piece1_edge']} <-> "
                  f"{match['piece2_id']}-{match['piece2_edge']}: {match['similarity']:.4f}")
    
    def analyze_similarity_distribution(self):
        """Visualize the distribution of similarity scores"""   
        # Print statistics
        stats = {
            "min": min(self.all_similarities),
            "max": max(self.all_similarities),
            "mean": np.mean(self.all_similarities),
            "median": np.median(self.all_similarities),
            "std_dev": np.std(self.all_similarities),
            "matches_pct": len(self.matches) / len(self.all_similarities) * 100
        }
        
        print(f"Similarity statistics:")
        print(f"  - Min: {stats['min']:.4f}")
        print(f"  - Max: {stats['max']:.4f}")
        print(f"  - Mean: {stats['mean']:.4f}")
        print(f"  - Median: {stats['median']:.4f}")
        print(f"  - Std Dev: {stats['std_dev']:.4f}")
        print(f"  - Matches above threshold: {len(self.matches)} ({stats['matches_pct']:.2f}%)")

        # Create visualization of similarity distribution
        plt.figure(figsize=(12, 6))
        
        # Split data into matches and non-matches
        match_similarities_set = set(match['similarity'] for match in self.matches)
        non_match_similarities = [s for s in self.all_similarities if s not in match_similarities_set]
        # Set up histogram bins
        bins = np.linspace(0, 1, 50)  # 50 bins from 0 to 1
        
        # Plot histograms
        plt.hist(non_match_similarities, bins=bins, alpha=0.7, color='red', 
                label=f'Non-matches (n={len(non_match_similarities)})')
        plt.hist(match_similarities_set, bins=bins, alpha=0.7, color='green', 
                label=f'Matches (n={len(match_similarities_set)})')
        
        # Add threshold line
        plt.axvline(x=self.threshold, color='blue', linestyle='--', 
                    label=f'Threshold = {self.threshold:.2f}')
        
        # Add statistics to plot
        stats_text = (f"Statistics:\n"
                    f"Min: {stats['min']:.4f}\n"
                    f"Max: {stats['max']:.4f}\n"
                    f"Mean: {stats['mean']:.4f}\n"
                    f"Median: {stats['median']:.4f}\n"
                    f"Std Dev: {stats['std_dev']:.4f}")
        
        plt.text(0.02, 0.98, stats_text, transform=plt.gca().transAxes,
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        # Set labels and title
        plt.xlabel('Similarity Score')
        plt.ylabel('Frequency')
        plt.title('Distribution of Edge Similarity Scores')
        plt.legend()
        plt.grid(alpha=0.3)
        
        # Save figure
        plt.tight_layout()
        plt.savefig('similarity_distribution.png')
        print("Saved similarity distribution visualization to 'similarity_distribution.png'")
        plt.close()

    def visualize_processed_edges(self, num_examples):
        """Visualize processed edges exactly as used by the matcher"""
        print(f"Visualizing processed edges for top {num_examples} matches...")
        
        # Sort matches by similarity (highest first)
        sorted_matches = sorted(self.matches, key=lambda x: x['similarity'], reverse=True)
        top_matches = sorted_matches[:min(num_examples, len(sorted_matches))]
        
        # Create figure with enough rows for all matches
        fig = plt.figure(figsize=(12, 5*len(top_matches)))
        
        for i, match in enumerate(top_matches):
            piece1_id = match['piece1_id']
            piece2_id = match['piece2_id']
            edge1_id = match['piece1_edge']
            edge2_id = match['piece2_edge']
            similarity = match['similarity']
            
            # Get edge objects
            male_edge = match['male_edge_obj']
            female_edge = match['female_edge_obj']
            
            # Create subplot
            ax = fig.add_subplot(len(top_matches), 1, i+1)
            
            # Get the processed edge pairs exactly as matcher uses them
            male_points, female_points, compatible = self.get_processed_edge_pair(male_edge, female_edge)
            
            if compatible and male_points is not None and female_points is not None:
                # Plot the processed edges
                ax.plot(male_points[:, 0], male_points[:, 1], 'r-', 
                       label=f"Male: {piece1_id}-{edge1_id}", linewidth=2)
                ax.plot(female_points[:, 0], female_points[:, 1], 'b-', 
                       label=f"Female: {piece2_id}-{edge2_id}", linewidth=2)
                
                # Get distance information from matcher
                _, comparison_data = self.matcher.match_with_data(male_edge, female_edge)
                
                if comparison_data and 'distances' in comparison_data and 'closest_indices' in comparison_data:
                    distances = comparison_data['distances']
                    closest_indices = comparison_data['closest_indices']
                    
                    # Draw distance lines
                    for j in range(len(male_points)):
                        closest_idx = closest_indices[j]
                        ax.plot([male_points[j,0], female_points[closest_idx,0]],
                               [male_points[j,1], female_points[closest_idx,1]],
                               'g-', alpha=0.5, lw=0.5)
                    
                    # Add distance statistics to title
                    max_dist = np.max(distances)
                    mean_dist = np.mean(distances)
                    title = (f"Match {i+1}: {piece1_id}-{edge1_id} ↔ {piece2_id}-{edge2_id}\n"
                            f"Similarity: {similarity:.4f}, Max Dist: {max_dist:.2f}, Mean Dist: {mean_dist:.2f}")
                else:
                    title = f"Match {i+1}: {piece1_id}-{edge1_id} ↔ {piece2_id}-{edge2_id}, Similarity: {similarity:.4f}"
                
                ax.set_title(title)
                ax.set_aspect('equal')
                ax.legend(loc='best')
                ax.grid(True, alpha=0.3)
                
                # Set reasonable axis limits
                all_x = np.concatenate([male_points[:, 0], female_points[:, 0]])
                all_y = np.concatenate([male_points[:, 1], female_points[:, 1]])
                margin = max(np.ptp(all_x), np.ptp(all_y)) * 0.1
                ax.set_xlim(np.min(all_x) - margin, np.max(all_x) + margin)
                ax.set_ylim(np.min(all_y) - margin, np.max(all_y) + margin)
            else:
                ax.text(0.5, 0.5, f"Could not process edge pair\nSimilarity: {similarity:.4f}", 
                       ha='center', va='center', transform=ax.transAxes)
        
        # Adjust spacing between subplots
        fig.tight_layout()
        fig.savefig('processed_edge_matches.png', dpi=150, bbox_inches='tight')
        plt.close(fig)
        
        print(f"Saved processed edge matches visualization to 'processed_edge_matches.png'")
    
    def compare_raw_vs_processed(self, match_idx=0):
        """Compare raw vs processed edges for a specific match"""
        if match_idx >= len(self.matches):
            print(f"Match index {match_idx} out of range")
            return
            
        match = self.matches[match_idx]
        male_edge = match['male_edge_obj']
        female_edge = match['female_edge_obj']
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Plot raw edges
        male_raw = self.processed_edges[male_edge.id]  # Interpolated but not normalized
        female_raw = self.processed_edges[female_edge.id]
        
        ax1.plot(male_raw[:, 0], male_raw[:, 1], 'r-', label='Male (raw)', linewidth=2)
        ax1.plot(female_raw[:, 0], female_raw[:, 1], 'b-', label='Female (raw)', linewidth=2)
        ax1.set_title('Raw Interpolated Edges')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.set_aspect('equal')
        
        # Plot processed edges
        male_processed, female_processed, _ = self.get_processed_edge_pair(male_edge, female_edge)
        
        ax2.plot(male_processed[:, 0], male_processed[:, 1], 'r-', label='Male (processed)', linewidth=2)
        ax2.plot(female_processed[:, 0], female_processed[:, 1], 'b-', label='Female (processed)', linewidth=2)
        ax2.set_title('Processed Edges (Normalized)')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        ax2.set_aspect('equal')
        
        plt.tight_layout()
        plt.savefig(f'raw_vs_processed_match_{match_idx}.png', dpi=150, bbox_inches='tight')
        plt.close()
        print(f"Saved raw vs processed comparison to 'raw_vs_processed_match_{match_idx}.png'")
    
    def evaluate_matching_quality(self):
        """Evaluate matching quality using statistical measures"""
        if not self.all_similarities:
            print("No similarity data to evaluate")
            return
            
        # Calculate separation between match and non-match distributions
        match_similarities = [match['similarity'] for match in self.matches]
        non_matches = [s for s in self.all_similarities if s <= self.threshold]
        
        metrics = {
            'num_total_comparisons': len(self.all_similarities),
            'num_matches': len(self.matches),
            'match_rate': len(self.matches) / len(self.all_similarities),
            'avg_match_similarity': np.mean(match_similarities) if match_similarities else 0,
            'min_match_similarity': min(match_similarities) if match_similarities else 0,
            'avg_non_match_similarity': np.mean(non_matches) if non_matches else 0,
            'max_non_match_similarity': max(non_matches) if non_matches else 0,
            'separation': (np.mean(match_similarities) - np.mean(non_matches)) 
                          if match_similarities and non_matches else 0
        }
        
        # Print evaluation report
        print("\nEdge Matching Evaluation Report:")
        print(f"Total comparisons: {metrics['num_total_comparisons']}")
        print(f"Matches found: {metrics['num_matches']} ({metrics['match_rate']*100:.2f}%)")
        print(f"Average similarity for matches: {metrics['avg_match_similarity']:.4f}")
        print(f"Minimum similarity for matches: {metrics['min_match_similarity']:.4f}")
        print(f"Average similarity for non-matches: {metrics['avg_non_match_similarity']:.4f}")
        print(f"Maximum similarity for non-matches: {metrics['max_non_match_similarity']:.4f}")
        print(f"Separation between match/non-match distributions: {metrics['separation']:.4f}")
        
        return metrics
         
    def run(self):
        """Run the complete puzzle solving process"""
        # Step 1: Load and categorize edges
        self.load_edges()

        # Step 2: Initialize matcher and extract processed edges
        self.initialize_matcher()
        
        # Step 3: Find matching edges
        self.find_matches()
        
        if self.matches:
            # Step 4: Analyze and visualize results using processed edges
            self.analyze_similarity_distribution()
            self.evaluate_matching_quality()
            self.visualize_processed_edges(num_examples=len(self.matches))
            
            print(f"Generating raw vs processed comparisons for all {len(self.matches)} matches...")
            for i in range(len(self.matches)):
                self.compare_raw_vs_processed(i)
        
        return self.matches


def main():
    """Main function to run the puzzle solver"""
    # Load the puzzle data
    data_file_path = r"sample_data\sample_01\data.json" 
        
    print(f"Loading puzzle data from: {data_file_path}")
    
    try:
        with open(data_file_path, 'r') as file:
            puzzle_pieces = json.load(file)
        
        print(f"Loaded {len(puzzle_pieces)} puzzle pieces")
        
        # Create and run the puzzle solver with higher threshold
        solver = PuzzleSolver(puzzle_pieces, threshold=0.90, debug=True)
        matches = solver.run()
        
        print(f"Found {len(matches)} matching edges")
        
        return matches
        
    except FileNotFoundError:
        print(f"Error: Could not find data file at {data_file_path}")
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON format in {data_file_path}")
    except Exception as e:
        print(f"Error: {e}")
    
    return []


if __name__ == "__main__":
    main()