public static int numberOfSubstrings(String s) {
  
  int n = s.length();
  int[] a = new int[n];
  int tot1 = n;
  int ans = 0;
  int i = 0;
  
  
  for (int j = 0; j < n; j++) {
    if (s.charAt(j) == '0') {
      a[i++] = j;
      tot1--;
    }
  }
  
  
  for (int left = 0; left < n; left++) {
    if (s.charAt(left) == '1') {
      ans += a[i] - left;
    }
    
    
    for (int k = i; k < i + tot1 - 1; k++) {
      int cnt0 = k - i + 1;
      if (cnt0 * cnt0 > tot1) {
        break;
      }
      int cnt1 = a[k] - left - (k - i);
      
      
      ans += Math.max(a[k + 1] - a[k] - Math.max(cnt0 * cnt0 - cnt1, 0), 0);
    }
    
    
    if (s.charAt(left) == '0') {
      i++;
    }
  }
  
  
  return ans;
}
