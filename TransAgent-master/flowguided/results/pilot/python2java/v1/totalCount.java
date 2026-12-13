public static int totalCount(int n, String s) {
    
    int mod = (int)Math.pow(10, 9) + 7;
    int ans = 0;

    
    for (int i = 0; i < n; i++) {
        
        if (s.charAt(i) == s.charAt(0)) {
            
            ans += (n - i);
            ans %= mod;
