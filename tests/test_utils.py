"""
Unit tests for utility functions.
"""
import pytest
from datetime import datetime
from app.utils.pagination import parse_cursor, format_cursor
from app.utils.validation import parse_pagination_params


class TestPagination:
    """Test pagination utilities"""
    
    def test_parse_cursor_valid(self):
        """Test parsing valid cursor"""
        cursor = "2025-11-04T10:00:01+00:00,12345"
        result = parse_cursor(cursor)
        
        assert result is not None
        assert isinstance(result[0], datetime)
        assert result[1] == 12345
    
    def test_parse_cursor_invalid(self):
        """Test parsing invalid cursor"""
        assert parse_cursor("invalid") is None
        assert parse_cursor("") is None
        assert parse_cursor(None) is None
    
    def test_format_cursor(self):
        """Test formatting cursor"""
        dt = datetime(2025, 11, 4, 10, 0, 1)
        cursor = format_cursor(dt, 12345)
        
        assert "2025-11-04" in cursor
        assert "12345" in cursor


class TestValidation:
    """Test validation utilities"""
    
    def test_parse_pagination_params_defaults(self):
        """Test parsing with default values"""
        params = parse_pagination_params({})
        
        assert params.pageIndex == 0
        assert params.pageSize == 25
        assert params.sorting == []
        assert params.columnFilters == []
    
    def test_parse_pagination_params_with_values(self):
        """Test parsing with provided values"""
        query_params = {
            "pageIndex": "2",
            "pageSize": "50",
            "query": "test",
            "sorting": '[{"id":"primer_apellido","desc":true}]',
            "columnFilters": '[{"id":"sexo","value":"F"}]'
        }
        
        params = parse_pagination_params(query_params)
        
        assert params.pageIndex == 2
        assert params.pageSize == 50
        assert params.query == "test"
        assert len(params.sorting) == 1
        assert params.sorting[0].id == "primer_apellido"
        assert params.sorting[0].desc is True
        assert len(params.columnFilters) == 1
        assert params.columnFilters[0].id == "sexo"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
