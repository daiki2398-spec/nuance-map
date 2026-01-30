
const API_URL = 'http://localhost:8001/search'

async function test() {
    console.log("Testing Backend Security...")

    // 1. No Token
    try {
        const res = await fetch(`${API_URL}?q=test`)
        console.log(`No Token: Status ${res.status}`) // Expect 403 (Not Authenticated)
        if (res.status === 403) console.log("PASS: No token blocked")
        else console.error("FAIL: No token allowed or wrong status")
    } catch (e) { console.error("Network error", e) }

    // 2. Invalid Token
    try {
        const res = await fetch(`${API_URL}?q=test`, {
            headers: { 'Authorization': 'Bearer invalid_token_123' }
        })
        console.log(`Invalid Token: Status ${res.status}`) // Expect 401 (Invalid Token)
        if (res.status === 401) console.log("PASS: Invalid token rejected")
        else console.error("FAIL: Invalid token allowed or wrong status")
    } catch (e) { console.error("Network error", e) }
}

test()
