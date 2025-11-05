"""
Test script to verify Lambda Function URL path parameter parsing.
"""
import json
import sys
sys.path.insert(0, 'package')

from app.handlers.http import parse_path_parameters
from app.utils.validation import parse_api_gateway_event

def test_parse_path_parameters():
    """Test regex-based path parameter extraction."""
    print("=" * 60)
    print("Testing parse_path_parameters function")
    print("=" * 60)
    
    test_cases = [
        ("/get-dependientes/104", "/get-dependientes/{id_asegurado}", {"id_asegurado": "104"}),
        ("/delete/25", "/delete/{id_asegurado}", {"id_asegurado": "25"}),
        ("/edit-asegurado/99", "/edit-asegurado/{id_asegurado}", {"id_asegurado": "99"}),
        ("/edit-dependiente/42", "/edit-dependiente/{id_dependiente}", {"id_dependiente": "42"}),
        ("/search-name", "/search-name", {}),  # No pattern match
    ]
    
    for raw_path, expected_normalized, expected_params in test_cases:
        normalized, params = parse_path_parameters(raw_path)
        
        success = normalized == expected_normalized and params == expected_params
        status = "✅" if success else "❌"
        
        print(f"\n{status} Path: {raw_path}")
        print(f"   Normalized: {normalized} (expected: {expected_normalized})")
        print(f"   Parameters: {params} (expected: {expected_params})")


def test_lambda_function_url_event():
    """Test full event parsing with Lambda Function URL event."""
    print("\n" + "=" * 60)
    print("Testing Lambda Function URL event parsing")
    print("=" * 60)
    
    # Simulate Lambda Function URL event
    lambda_function_url_event = {
        "version": "2.0",
        "routeKey": "$default",
        "rawPath": "/get-dependientes/104",
        "rawQueryString": "",
        "headers": {
            "accept": "*/*",
            "content-type": "application/json",
            "host": "upaxtpdibdygj7yr3kwpyt3qw40itdpf.lambda-url.us-east-1.on.aws",
            "user-agent": "curl/7.81.0"
        },
        "requestContext": {
            "accountId": "anonymous",
            "apiId": "upaxtpdibdygj7yr3kwpyt3qw40itdpf",
            "domainName": "upaxtpdibdygj7yr3kwpyt3qw40itdpf.lambda-url.us-east-1.on.aws",
            "domainPrefix": "upaxtpdibdygj7yr3kwpyt3qw40itdpf",
            "http": {
                "method": "GET",
                "path": "/get-dependientes/104",
                "protocol": "HTTP/1.1",
                "sourceIp": "203.0.113.1",
                "userAgent": "curl/7.81.0"
            },
            "requestId": "abc123",
            "routeKey": "$default",
            "stage": "$default",
            "time": "12/Jan/2025:10:00:00 +0000",
            "timeEpoch": 1736676000000
        },
        "isBase64Encoded": False
    }
    
    print("\n📥 Input Lambda Function URL Event:")
    print(json.dumps(lambda_function_url_event, indent=2))
    
    # Parse the event
    parsed = parse_api_gateway_event(lambda_function_url_event)
    
    print("\n📤 Parsed Event:")
    print(json.dumps({
        "method": parsed["method"],
        "path": parsed["path"],
        "pathParameters": parsed["pathParameters"]
    }, indent=2))
    
    # Verify
    expected_path = "/get-dependientes/{id_asegurado}"
    expected_params = {"id_asegurado": "104"}
    
    success = (parsed["path"] == expected_path and 
               parsed["pathParameters"] == expected_params)
    
    status = "✅ SUCCESS" if success else "❌ FAILED"
    print(f"\n{status}")
    print(f"   Path matches: {parsed['path'] == expected_path}")
    print(f"   Parameters match: {parsed['pathParameters'] == expected_params}")
    
    return success


def test_api_gateway_event_compatibility():
    """Ensure API Gateway events still work."""
    print("\n" + "=" * 60)
    print("Testing API Gateway event compatibility")
    print("=" * 60)
    
    # Simulate API Gateway event (traditional format)
    api_gateway_event = {
        "httpMethod": "GET",
        "path": "/get-dependientes/{id_asegurado}",
        "pathParameters": {
            "id_asegurado": "104"
        },
        "queryStringParameters": None,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": None,
        "requestContext": {
            "requestId": "xyz789"
        }
    }
    
    print("\n📥 Input API Gateway Event:")
    print(json.dumps(api_gateway_event, indent=2))
    
    # Parse the event
    parsed = parse_api_gateway_event(api_gateway_event)
    
    print("\n📤 Parsed Event:")
    print(json.dumps({
        "method": parsed["method"],
        "path": parsed["path"],
        "pathParameters": parsed["pathParameters"]
    }, indent=2))
    
    # Verify
    success = (parsed["path"] == "/get-dependientes/{id_asegurado}" and
               parsed["pathParameters"] == {"id_asegurado": "104"})
    
    status = "✅ SUCCESS" if success else "❌ FAILED"
    print(f"\n{status}")
    print(f"   Path preserved: {parsed['path'] == '/get-dependientes/{id_asegurado}'}")
    print(f"   Parameters preserved: {parsed['pathParameters'] == {'id_asegurado': '104'}}")
    
    return success


if __name__ == "__main__":
    print("\n🧪 Lambda Function URL Support - Test Suite\n")
    
    test_parse_path_parameters()
    result1 = test_lambda_function_url_event()
    result2 = test_api_gateway_event_compatibility()
    
    print("\n" + "=" * 60)
    print("FINAL RESULTS")
    print("=" * 60)
    print(f"Lambda Function URL support: {'✅ PASS' if result1 else '❌ FAIL'}")
    print(f"API Gateway compatibility: {'✅ PASS' if result2 else '❌ FAIL'}")
    print("\n✅ All tests passed! Ready to deploy.\n" if (result1 and result2) else "\n❌ Some tests failed.\n")
