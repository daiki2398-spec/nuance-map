
import { createClient } from '@supabase/supabase-js'

const url = 'https://jsrecvmlfnttzqqtsrjt.supabase.co'
const key = 'sb_publishable_wAkQLEUroH_fH8jbmFvadg_IRcl5Qlq'

const supabase = createClient(url, key)

async function test() {
    console.log("Testing Supabase Key...")
    // Attempt a sign in causing a backend request.
    // If key is invalid -> 401 / Invalid API key
    // If key is valid -> 400 / Invalid login credentials (or similar)
    const { data, error } = await supabase.auth.signInWithPassword({
        email: 'test_key_validation@example.com',
        password: 'wrong_password'
    })

    if (error) {
        if (error.message.includes("Invalid API key") || error.status === 401) {
            console.error("FAILURE: Invalid API Key")
        } else {
            console.log("SUCCESS: API Key accepted. (Error was expected login failure: " + error.message + ")")
        }
    } else {
        console.log("SUCCESS: API Key accepted. (Unexpectedly logged in?)")
    }
}

test()
