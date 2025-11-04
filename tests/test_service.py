"""
Unit tests for the service layer.
Run with: pytest tests/
"""
import pytest
from unittest.mock import Mock, patch
from app.services.seguros import SegurosService
from app.domain.models import NotFoundError, ValidationError


class TestSegurosService:
    """Test suite for SegurosService"""
    
    @pytest.fixture
    def service(self):
        """Create a service instance for testing"""
        return SegurosService()
    
    @pytest.fixture
    def mock_repo(self, service):
        """Mock the repository"""
        with patch.object(service, 'repo') as mock:
            yield mock
    
    def test_search_asegurados_by_name_success(self, service, mock_repo):
        """Test successful search"""
        # Arrange
        mock_repo.search_asegurados_by_name.return_value = (
            [{"id": 1, "primer_nombre": "Juan"}],
            1,
            None
        )
        
        # Act
        result = service.search_asegurados_by_name(
            query="Juan",
            page_index=0,
            page_size=25
        )
        
        # Assert
        assert result["totalCount"] == 1
        assert len(result["data"]) == 1
        assert result["data"][0]["primer_nombre"] == "Juan"
        mock_repo.search_asegurados_by_name.assert_called_once()
    
    def test_get_dependientes_asegurado_not_found(self, service, mock_repo):
        """Test getting dependientes when asegurado doesn't exist"""
        # Arrange
        mock_repo.get_asegurado_by_id.return_value = None
        
        # Act & Assert
        with pytest.raises(NotFoundError):
            service.get_dependientes_by_asegurado(asegurado_id=999)
    
    def test_create_asegurado_success(self, service, mock_repo):
        """Test successful asegurado creation"""
        # Arrange
        mock_repo.create_asegurado_with_dependientes.return_value = {
            "id": 1,
            "primer_nombre": "Juan",
            "dependientes": []
        }
        
        request_data = {
            "asegurado": {
                "primer_nombre": "Juan",
                "primer_apellido": "Pérez"
            },
            "dependientes": []
        }
        
        # Act
        result = service.create_asegurado_with_dependientes(request_data)
        
        # Assert
        assert result["id"] == 1
        assert result["primer_nombre"] == "Juan"
        mock_repo.create_asegurado_with_dependientes.assert_called_once()
    
    def test_delete_asegurado_success(self, service, mock_repo):
        """Test successful asegurado deletion"""
        # Arrange
        mock_repo.delete_asegurado_and_exclusive_dependientes.return_value = True
        
        # Act
        result = service.delete_asegurado(asegurado_id=1)
        
        # Assert
        assert result is True
        mock_repo.delete_asegurado_and_exclusive_dependientes.assert_called_once_with(1)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
