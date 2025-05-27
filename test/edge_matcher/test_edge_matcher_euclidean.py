import json
import math
import os
import pytest
from puzzle_solver.model import Edge, Point
from puzzle_solver.model.edge import EdgeType
from puzzle_solver.edge_matcher.euclidean.edge_matcher import MaxPointDistanceEdgeMatcher

class TestMaxPointDistanceEdgeMatcher:
    def setup_method(self) -> None:
        self.matcher = MaxPointDistanceEdgeMatcher()
        
        # Create points for our test edges
        male_points = [Point(0, 0), Point(1, 1), Point(2, 0), Point(3, 1), Point(4, 0), Point(5, 0)]
        female_points = [Point(0, 0), Point(1, -1), Point(2, 0), Point(3, -1), Point(4, 0), Point(5, 0)]
        
        # Create edges with appropriate IDs
        self.straight_edge = Edge([], "straight", piece_id="p11")
        self.male_edge = Edge(male_points, "male", piece_id="p11")
        self.female_edge = Edge(female_points, "female", piece_id="p11")
        
        # Ensure correct edge types
        self.straight_edge.type = EdgeType.OUTER
        self.male_edge.type = EdgeType.MALE
        self.female_edge.type = EdgeType.FEMALE

    def test_match_compatible_edges(self) -> None:
        # Male and female edges should match
        similarity = self.matcher.match(self.male_edge, self.female_edge)
        assert similarity > 0
        
        # Reverse match should also work
        similarity_reverse = self.matcher.match(self.female_edge, self.male_edge)
        assert similarity_reverse > 0
        
        # Should be symmetric
        assert similarity == pytest.approx(similarity_reverse)
    
    def test_match_incompatible_edges(self) -> None:
        # Same type edges shouldn't match
        assert self.matcher.match(self.male_edge, self.male_edge) == 0
        assert self.matcher.match(self.female_edge, self.female_edge) == 0
        
        # Outer edges shouldn't match with any edge
        assert self.matcher.match(self.straight_edge, self.male_edge) == 0
        assert self.matcher.match(self.straight_edge, self.female_edge) == 0
    
    def test_edge_distance_calculation(self)-> None:
        distance = self.matcher.calc_edge_distance(self.male_edge, self.female_edge)
        # The maximum point distance should be positive
        assert distance > 0
        
        # Distance to self should be 0
        assert self.matcher.calc_edge_distance(self.male_edge, self.male_edge) == 0
    
    def test_edge_similarity_calculation(self)-> None:
        # Similarity to self should be 1.0
        assert self.matcher.calc_edge_similarity(self.male_edge, self.male_edge) == pytest.approx(1.0)
        
        # Similarity should decrease with distance
        similarity = self.matcher.calc_edge_similarity(self.male_edge, self.female_edge)
        assert 0 < similarity < 1.0

    def test_with_real_data(self) -> None:
        """Test the edge matcher with real data from data.json"""
        # Find the data file
        potential_paths = [
            os.path.join("sample_data", "sample_01", "data.json"),
            os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
                         "sample_data", "sample_01", "data.json"),
            os.path.join("c:", "Users", "lamba", "Documents", "SMT 3", "Robotik", "loesung",
                         "sample_data", "sample_01", "data.json")
        ]
        
        data_path = None
        for path in potential_paths:
            if os.path.exists(path):
                data_path = path
                break
                
        if data_path is None:
            pytest.skip("Data file not found. Skipping test.")
            
        # Load the JSON data
        with open(data_path, 'r') as file:
            data = json.load(file)
            
        # Extract contour points from first piece
        if not data or "geometry" not in data[0] or "contour" not in data[0]["geometry"]:
            pytest.skip("Invalid data format in JSON file")
            
        contour_points = data[0]["geometry"]["contour"][0]["control_points"]
        points = [Point(float(point["x"]), float(point["y"])) for point in contour_points]
        
        # Split the contour into two segments to create test edges
        mid_point = len(points) // 2
        edge1_points = points[:mid_point]
        edge2_points = points[mid_point:]
        
        # Create edges with appropriate types for testing
        edge1 = Edge(edge1_points, "real_edge1")
        edge2 = Edge(edge2_points, "real_edge2")
        edge1.type = EdgeType.MALE
        edge2.type = EdgeType.FEMALE
        
        # Test the matcher with various interpolation point counts
        for point_count in [20, 50, 100]:
            # Create matcher with specific point count
            matcher = MaxPointDistanceEdgeMatcher(point_count=point_count)
            
            # Get interpolated edges
            interp_edge1 = edge1.get_edge_with_point_count(point_count)
            interp_edge2 = edge2.get_edge_with_point_count(point_count)
            
            # Verify interpolation creates the specified number of points
            assert len(interp_edge1.get_points()) == point_count
            assert len(interp_edge2.get_points()) == point_count
            
            # Test edge distance calculation with interpolated edges
            distance = matcher.calc_edge_distance(edge1, edge2)
            assert isinstance(distance, float)
            assert math.isfinite(distance)
            
            # Test similarity calculation
            similarity = matcher.match(edge1, edge2)
            assert 0 <= similarity <= 1.0
            assert similarity > 0  # Different edge types should have non-zero similarity
            
            # Test optimal decay factor calculation
            custom_matcher = MaxPointDistanceEdgeMatcher([edge1, edge2], point_count=point_count)
            assert 0 < custom_matcher.decay_factor < 1.0