#!/bin/bash

echo "=== Getting fresh admin token..."
ADMIN_LOGIN=$(curl -s -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"TestPass123"}')

ADMIN_TOKEN=$(echo "$ADMIN_LOGIN" | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

echo "✅ Admin Token obtained"

echo -e "\n=== Getting fresh user token..."
USER_LOGIN=$(curl -s -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"charlie@example.com","password":"TestPass123"}')

USER_TOKEN=$(echo "$USER_LOGIN" | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

echo "✅ User Token obtained"

echo -e "\n=== ORGANIZATION API TESTS ==="
echo ""

# Test 1: Create organization (admin only)
echo "Test 1: Create organization (admin only) - 201 Expected"
curl -s -X POST http://127.0.0.1:8000/organizations \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{
    "name": "Tech Innovations Inc",
    "code": "TECH-001",
    "description": "Leading technology company",
    "email": "contact@techinnovations.com",
    "phone": "+1-555-0001",
    "address": "456 Tech Boulevard, Silicon Valley, CA"
  }' | python3 -m json.tool
echo ""

# Test 2: Create organization with duplicate name (should fail)
echo "Test 2: Create organization with duplicate name - 400 Expected"
curl -s -X POST http://127.0.0.1:8000/organizations \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{
    "name": "Tech Innovations Inc",
    "code": "TECH-002",
    "description": "Different code, same name"
  }' | python3 -m json.tool
echo ""

# Test 3: List all organizations (admin only)
echo "Test 3: List all organizations (admin only) - 200 Expected"
curl -s -X GET http://127.0.0.1:8000/organizations \
  -H "Authorization: Bearer $ADMIN_TOKEN" | python3 -m json.tool
echo ""

# Test 4: Get organization by ID
echo "Test 4: Get organization by ID (organization 1) - 200 Expected"
curl -s -X GET http://127.0.0.1:8000/organizations/1 \
  -H "Authorization: Bearer $ADMIN_TOKEN" | python3 -m json.tool
echo ""

# Test 5: Update organization
echo "Test 5: Update organization (organization 1) - 200 Expected"
curl -s -X PUT http://127.0.0.1:8000/organizations/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{
    "name": "Default Organization Updated",
    "email": "updated@default.org"
  }' | python3 -m json.tool
echo ""

# Test 6: Non-admin cannot create organization (should fail 403)
echo "Test 6: Non-admin cannot create organization - 403 Expected"
curl -s -X POST http://127.0.0.1:8000/organizations \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $USER_TOKEN" \
  -d '{
    "name": "Unauthorized Org",
    "code": "UNAUTH-001"
  }' | python3 -m json.tool
echo ""

# Test 7: Non-admin cannot list organizations (should fail 403)
echo "Test 7: Non-admin cannot list organizations - 403 Expected"
curl -s -X GET http://127.0.0.1:8000/organizations \
  -H "Authorization: Bearer $USER_TOKEN" | python3 -m json.tool
echo ""

# Test 8: Get non-existent organization (should fail 404)
echo "Test 8: Get non-existent organization - 404 Expected"
curl -s -X GET http://127.0.0.1:8000/organizations/999 \
  -H "Authorization: Bearer $ADMIN_TOKEN" | python3 -m json.tool
echo ""

# Test 9: Try to delete organization 1 (should fail - has users)
echo "Test 9: Try to delete organization 1 (has users) - 400 Expected"
curl -s -X DELETE http://127.0.0.1:8000/organizations/1 \
  -H "Authorization: Bearer $ADMIN_TOKEN" | python3 -m json.tool
echo ""

# Test 10: No authentication (should fail 401)
echo "Test 10: No authentication - 401 Expected"
curl -s -X GET http://127.0.0.1:8000/organizations | python3 -m json.tool
echo ""

