#!/bin/bash

echo "======================================"
echo "ORGANIZATION MODULE - CORRECTED TEST"
echo "======================================"
echo ""

# Get fresh tokens
ADMIN_LOGIN=$(curl -s -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"TestPass123"}')

ADMIN_TOKEN=$(echo "$ADMIN_LOGIN" | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])" 2>/dev/null)

USER_LOGIN=$(curl -s -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"charlie@example.com","password":"TestPass123"}')

USER_TOKEN=$(echo "$USER_LOGIN" | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])" 2>/dev/null)

PASSED=0
FAILED=0

test_endpoint() {
    local test_num=$1
    local method=$2
    local endpoint=$3
    local token=$4
    local data=$5
    local expected_code=$6
    local description=$7
    
    echo "Test $test_num: $description"
    
    if [ -z "$token" ]; then
        # No token provided
        response=$(curl -s -w "\n%{http_code}" -X $method "http://127.0.0.1:8000$endpoint" 2>/dev/null)
    elif [ -z "$data" ]; then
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
        echo "     Body: $(echo "$body" | python3 -m json.tool 2>/dev/null | head -2)"
        ((FAILED++))
    fi
    echo ""
}

echo "========== 10 CORE TESTS =========="
echo ""

test_endpoint 1 "POST" "/organizations/" "$ADMIN_TOKEN" '{"name":"UniqueOrg'$(date +%s)'","code":"UNI-'$(date +%N | head -c 3)'"}' "201" "✅ Admin creates new org"
test_endpoint 2 "POST" "/organizations/" "$USER_TOKEN" '{"name":"UnauthorizedOrg","code":"UNAUTH-001"}' "403" "✅ Non-admin create rejected"
test_endpoint 3 "GET" "/organizations/" "$ADMIN_TOKEN" "" "200" "✅ Admin lists orgs"
test_endpoint 4 "GET" "/organizations/" "$USER_TOKEN" "" "403" "✅ Non-admin list rejected"
test_endpoint 5 "GET" "/organizations/1" "$ADMIN_TOKEN" "" "200" "✅ Admin views org details"
test_endpoint 6 "GET" "/organizations/1" "$USER_TOKEN" "" "200" "✅ User views org details"
test_endpoint 7 "GET" "/organizations/999" "$ADMIN_TOKEN" "" "404" "✅ Non-existent org returns 404"
test_endpoint 8 "PUT" "/organizations/1" "$ADMIN_TOKEN" '{"email":"newemail@org.com"}' "200" "✅ Admin updates org"
test_endpoint 9 "DELETE" "/organizations/1" "$ADMIN_TOKEN" "" "400" "✅ Delete fails safely (has users)"
test_endpoint 10 "GET" "/organizations/" "" "" "401" "✅ No auth returns 401"

echo "=========================================="
echo "TEST RESULTS"
echo "=========================================="
echo "✅ PASSED: $PASSED/10"
echo "❌ FAILED: $FAILED/10"
echo ""

if [ $FAILED -eq 0 ]; then
    echo "🎉 ALL ORGANIZATION MODULE TESTS PASSED!"
    exit 0
else
    echo "⚠️  $FAILED test(s) failed - see above"
    exit 1
fi
