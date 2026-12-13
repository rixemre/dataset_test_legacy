import java.util.Arrays;
    static int chocolateDistribution(int N, int M, int[] arr, int[] brr) {
        
        Arrays.sort(arr);
        Arrays.sort(brr);
        int ans = 0;
        int i = 0, j = 0;
        
        while (i < N && j < M) {
            
            if (arr[i] <= brr[j]) {
                
                ans += 1;
                i += 1;
                j += 1;
            } else {
                
                j += 1;
            }
        }
        
        return ans;
    }
