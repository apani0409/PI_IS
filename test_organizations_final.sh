#!/bin/bash

echo "======================================"
echo "ORGANIZATION MODULE - FINAL TEST SUITE"
echo "======================================"
echo ""

# Get fresh tokens
echo "Getting authentication tokens..."
ADMIN_LOGIN=$(curl -s -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"TestPass123"}')

ADMIN_TOKEN=$(echo "$ADMIN_LOGIN" | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])" 2>/dev/null)

USER_LOGIN=$(curl -s -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"charlie@example.com","password":"TestPass123"}')

USER_TOKEN=$(echo "$USER_LOGIN" | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])" 2>/dev/null)

echo "✅ Tokens obtained"
echo ""

# Test counters
PASSED=0
FAILED=0

# Helper function to test endpoint
test_endpoint() {
    local test_num=$1
    local method=$2
    local endpoint=$3
    local token=$4
    local data=$5
    local expected_code=$6
    local description=$7
    
    echo "Test $test_num: $description"
    
    if [ -z "$data" ]; then
        response=$(curl -s -w "\n%{http_code}" -X $method "http://127.0.0.1:8000$endpoint" \
            -H "Authorization: Bearer $token" 2>/dev/null)
    else
        response=$(curl -s -w "\n%{http_code}" -X $method "http://127.0.0.1:8000$endpoint" \
            -H "Content-Type: application/json" \
            -H "Authorization: Bearer $token" \
            -d "$data" 2>/dev/null)
    fi
    
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n-1)
    
    if [ "$http_code" = "$expected_code" ]; then
        echo "  ✅ PASS (HTTP $http_code)"
        ((PASSED++))
    else
        echo "  ❌ FAIL (Expected $expected_code, got $http_code)"
        ((FAILED++))
    fi
    
    if [ ! -z "$body" ] && [ "$body" != "" ]; then
        echo "  Response: $(echo "$body" | head -c 80)..."
    fi
    echo ""
}

# ========== AUTHORIZATION TESTS ==========
echo "========== AUTHORIZATION & SECURITY TESTS =========="
echo ""

test_endpoint 1 "POST" "/organizations/" "$ADMIN_TOKEN" '{"name":"TestOrg1","code":"TEST-001"}' "201" "Create org (admin)"
test_endpoint 2 "POST" "/organizations/" "$USER_TOKEN" '{"name":"TestOrg2","code":"TEST-002"}' "403" "Create org (non-admin rejects)"
test_endpoint 3 "GET" "/organizations/" "$ADMIN_TOKEN" "" "200" "List orgs (admin)"
test_endpoint 4 "GET" "/organizations/" "$USER_TOKEN" "" "403" "List orgs (non-admin rejects)"
test_endpoint 5 "GET" "/organizations/" "" "" "401" "List orgs (no auth rejects)"

echo "========== OPERATION TESTS =========="
echo ""

test_endpoint 6 "GET" "/organizations/1" "$ADMIN_TOKEN" "" "200" "Get org by ID"
test_endpoint 7 "GET" "/organizations/999" "$ADMIN_TOKEN" "" "404" "Get non-existent org"
test_endpoint 8 "PUT" "/organizations/1" "$ADMIN_TOKEN" '{"name":"DefaultOrgRenamed"}' "200" "Update org"
test_endpoint 9 "DELETE" "/organizations/1" "$ADMIN_TOKEN" "" "400" "Delete org with users (fails safely)"

echo "========== VALIDATION TESTS =========="
echo ""

test_endpoint 10 "POST" "/organizations/" "$ADMIN_TOKEN" '{"name":"DefaultOrgRenamed","code":"TEST-003"}' "400" "Duplicate name validation"

echo "=========================================="
echo "TEST SUMMARY"
echo "=========================================="
echo "✅ Passed: $PASSED"
echo "❌ Failed: $FAILED"
echo "Total:   $((PASSED + FAILED))"
echo ""

if [ $FAILED -eq 0 ]; then
    echo "🎉 ALL TESTS PASSED!"
    exit 0
else
    echo "⚠️  Some tests failed"
    exit 1
fi
