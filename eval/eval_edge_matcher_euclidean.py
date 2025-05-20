import json
import time
import numpy as np
import matplotlib.pyplot as plt
from typing import List, Dict

from puzzle_solver.edge_matcher.euclidean.edge_matcher import MaxPointDistanceEdgeMatcher
from puzzle_solver.model.edge import Edge, EdgeType
from puzzle_solver.model.point import Point

class PuzzleSolver:
    """Main class for puzzle solving that utilizes the existing Edge and EdgeMatcher classes"""
    
    def __init__(self, puzzle_pieces_data: List[Dict], threshold: float = 0.90, debug: bool = False):
        """Initialize the puzzle solver with piece data and matching threshold"""
        self.puzzle_pieces = puzzle_pieces_data
        self.threshold = threshold
        self.all_edges = []
        self.male_edges = []
        self.female_edges = []
        self.outer_edges = []
        self.matches = []
        self.all_similarities = []
        self.matcher = None
        self.debug = debug
        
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
                edge = Edge(points, unique_id)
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
        """Initialize the edge matcher"""
        print("Initializing edge matcher...")
        start_time = time.time()
        
        # Use the MaxPointDistanceEdgeMatcher class with all edges
        self.matcher = MaxPointDistanceEdgeMatcher(self.all_edges)
        
        init_time = time.time() - start_time
        print(f"Matcher initialization took {init_time:.2f} seconds")
        print(f"Using decay factor: {self.matcher.decay_factor:.6f}")
    
    def find_matches(self):
        """Find matching edges between puzzle pieces using the matcher"""
        print("Starting edge matching process...")
        start_time = time.time()
        processed_pairs = set()
        total_comparisons = 0
        compatible_edges = 0
        self.all_comparisons = []
        
        for male_piece_id, male_edge, male_edge_id in self.male_edges:
            for female_piece_id, female_edge, female_edge_id in self.female_edges:
                # Skip comparisons between edges from the same piece
                if male_piece_id == female_piece_id:
                    print(f"Skipping comparison between piece {male_piece_id}, edge {male_edge_id} and piece {female_piece_id}, edge {female_edge_id}")
                    continue

                if male_piece_id > female_piece_id:
                    continue
                # Create a unique key for this edge pair (order-agnostic)
                edge_pair_key = tuple(sorted([
                    f"piece{male_piece_id}_{male_edge_id}",
                    f"piece{female_piece_id}_{female_edge_id}"
                ]))
                
                # Skip already processed pairs
                if edge_pair_key in processed_pairs:
                    print(f"Skipping already processed edge pair: {edge_pair_key}")
                    continue
                processed_pairs.add(edge_pair_key)
                
                total_comparisons += 1
                
                similarity, comparison_data = self.matcher.match_with_data(male_edge, female_edge)

                if self.debug and len(self.matches) < 5:  # Limit to 5 examples
                    self._debug_show_normalization(male_edge, female_edge)
                
                self.all_similarities.append(similarity)
                # Store ALL comparison results, not just matches
                self.all_comparisons.append({
                    "piece1_id": male_piece_id,
                    "piece2_id": female_piece_id,
                    "piece1_edge": male_edge_id,
                    "piece2_edge": female_edge_id,
                    "similarity": similarity,
                    "comparison_data": comparison_data
                })
                
                compatible_edges += 1
                
                # Save matches above threshold
                if similarity > self.threshold:
                    self.matches.append({
                        "piece1_id": male_piece_id,
                        "piece2_id": female_piece_id,
                        "piece1_edge": male_edge_id,
                        "piece2_edge": female_edge_id,
                        "similarity": similarity,
                        "comparison_data": comparison_data
                    })
        
        # Calculate statistics
        match_time = time.time() - start_time
        avg_similarity = np.mean(self.all_similarities) if self.all_similarities else 0
        max_similarity = np.max(self.all_similarities) if self.all_similarities else 0
        
        print(f"Matching completed in {match_time:.2f} seconds")
        print(f"Tested {total_comparisons} edge pairs, {compatible_edges} were compatible types")
        print(f"Match statistics: Avg similarity={avg_similarity:.4f}, Max similarity={max_similarity:.4f}")
        print(f"Found {len(self.matches)} matches above threshold {self.threshold}")
        
        # If no matches found, use top scoring pairs
        if not self.matches:
            print("\nNo matches above threshold. Finding top scoring pairs instead...")
            self._find_top_matches(10)
    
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
        match_similarities = [match['similarity'] for match in self.matches]
        non_match_similarities = [s for s in self.all_similarities if s not in match_similarities]
        
        # Set up histogram bins
        bins = np.linspace(0, 1, 50)  # 50 bins from 0 to 1
        
        # Plot histograms
        plt.hist(non_match_similarities, bins=bins, alpha=0.7, color='red', 
                label=f'Non-matches (n={len(non_match_similarities)})')
        plt.hist(match_similarities, bins=bins, alpha=0.7, color='green', 
                label=f'Matches (n={len(match_similarities)})')
        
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

    def visualize_physical_fit(self, num_examples=5):
        """Visualize how edges physically fit together using matcher's data"""
        print(f"Visualizing physical fit for top {num_examples} matches...")
        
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
            
            # Create edge IDs as used in the matcher
            edge1_key = f"piece{piece1_id}_{edge1_id}"
            edge2_key = f"piece{piece2_id}_{edge2_id}"
            
            # Get edges from cache
            edge1 = self.matcher.edge_cache.get(edge1_key)
            edge2 = self.matcher.edge_cache.get(edge2_key)
            
            # Create subplot with equal aspect ratio for this match
            ax = fig.add_subplot(len(top_matches), 1, i+1, aspect='equal')
            
            if edge1 and edge2:
                # Force recalculation of matching data for this specific pair
                _, comparison_data = self.matcher.match_with_data(edge1, edge2)
                
                # Safely check if we have valid comparison data before visualizing
                if comparison_data and 'male_points' in comparison_data and 'female_points' in comparison_data:
                    male_points = comparison_data['male_points']
                    female_points = comparison_data['female_points']

                    ax.plot(male_points[:, 0], male_points[:, 1], 'r-', 
                       label=f"Male: {piece1_id}-{edge1_id}", linewidth=2)
                    ax.plot(female_points[:, 0], female_points[:, 1], 'b-', 
                        label=f"Female: {piece2_id}-{edge2_id}", linewidth=2)
                    
                    if 'distances' in comparison_data and comparison_data['distances'] is not None and 'closest_indices' in comparison_data:
                        for i in range(len(male_points)):
                            closest_idx = comparison_data['closest_indices'][i]
                            # Use fixed values for better visibility
                            ax.plot([male_points[i,0], female_points[closest_idx,0]],
                                    [male_points[i,1], female_points[closest_idx,1]],
                                    'g-', alpha=0.7, lw=0.8) 
                        # Ensure consistent visualization by setting proper axis limits
                        all_x = np.concatenate([male_points[:, 0], female_points[:, 0]])
                        all_y = np.concatenate([male_points[:, 1], female_points[:, 1]])
                        
                        # Calculate range with a margin
                        x_min, x_max = np.min(all_x), np.max(all_x)
                        y_min, y_max = np.min(all_y), np.max(all_y)
                        
                        # Add margin (10% of the larger dimension)
                        x_range = x_max - x_min
                        y_range = y_max - y_min
                        margin = max(x_range, y_range) * 0.1
                        
                        # Set equal limits with margin
                        ax.set_xlim(x_min - margin, x_max + margin)
                        ax.set_ylim(y_min - margin, y_max + margin)
                    else:
                        # Just plot the points without distance data
                        ax.plot(male_points[:, 0], male_points[:, 1], 'r-', 
                                label=f"Male: {piece1_id}-{edge1_id}")
                        ax.plot(female_points[:, 0], female_points[:, 1], 'g-', 
                                label=f"Female: {piece2_id}-{edge2_id}")
                        
                        # Add markers at connection points
                        ax.plot(male_points[-1, 0], male_points[-1, 1], 'ro', markersize=8)
                        ax.plot(female_points[0, 0], female_points[0, 1], 'go', markersize=8)
                    
                    # Title with key information
                    title = f"Match {i+1}: {piece1_id}-{edge1_id} to {piece2_id}-{edge2_id}, Similarity = {similarity:.4f}"
                    ax.set_title(title)
                    
                    # Set aspect to equal for proper visualization
                    ax.set_aspect('equal')
                    ax.legend(loc='best')
                    ax.grid(True, alpha=0.3)
                else:
                    ax.text(0.5, 0.5, f"No valid comparison data available\nSimilarity: {similarity:.4f}", 
                            ha='center', va='center', transform=ax.transAxes)
            else:
                ax.text(0.5, 0.5, f"Edge data not found\nSimilarity: {similarity:.4f}", 
                        ha='center', va='center', transform=ax.transAxes)
        
        # Adjust spacing between subplots
        fig.tight_layout()
        fig.savefig('edge_matches.png')
        plt.close(fig)
        
        print(f"Saved edge matches visualization to 'edge_matches.png'")
    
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
    
    def _debug_show_normalization(self, edge1, edge2):
        """Visualize edges exactly as compared by the algorithm"""
        fig, ax = plt.subplots(figsize=(10, 6))  
        
        # Get the actual comparison data used by the algorithm
        _, comparison_data = self.matcher.match_with_data(edge1, edge2)
        
        if comparison_data and 'male_points' in comparison_data and 'female_points' in comparison_data:
            male_points = comparison_data['male_points']
            female_points = comparison_data['female_points']
            
            ax.plot(male_points[:, 0], male_points[:, 1], 'r-', label='Male (normalized)')
            ax.plot(female_points[:, 0], female_points[:, 1], 'b--', label='Female (processed)')
            ax.set_title("Algorithm Comparison View")
            ax.legend()
            
            # # Add direction arrows
            # for i in [0, -1]:
            #     ax.arrow(male_points[i,0], male_points[i,1],
            #             male_points[i,0]-male_points[i-1,0],
            #             male_points[i,1]-male_points[i-1,1],
            #             color='red', head_width=0.05)
            #     ax.arrow(female_points[i,0], female_points[i,1],
            #             female_points[i,0]-female_points[i-1,0],
            #             female_points[i,1]-female_points[i-1,1],
            #             color='blue', head_width=0.05)
            
            # Set equal aspect
            ax.set_aspect('equal')
            if 'distances' in comparison_data and comparison_data['distances'] is not None and 'closest_indices' in comparison_data:
                # Draw direct distance lines between points
                for i in range(len(male_points)):
                    closest_idx = comparison_data['closest_indices'][i]
                    # Use fixed values for better visibility
                    ax.plot([male_points[i,0], female_points[closest_idx,0]],
                            [male_points[i,1], female_points[closest_idx,1]],
                            'g-', alpha=0.7, lw=0.8)  # Solid green lines

        else:
            ax.text(0.5, 0.5, "No comparison data", ha='center', va='center')
        
        plt.tight_layout()
        plt.savefig('algorithm_comparison_view.png')  
        plt.close()
         
    def run(self):
        """Run the complete puzzle solving process"""
        # Step 1: Load and categorize edges
        self.load_edges()

        # Step 2: Initialize matcher
        self.initialize_matcher()
        
        # Step 3: Find matching edges
        self.find_matches()
        
        if self.matches:
            # Step 4: Analyze and visualize results
            self.analyze_similarity_distribution()
            self.evaluate_matching_quality()
            self.visualize_physical_fit()
        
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