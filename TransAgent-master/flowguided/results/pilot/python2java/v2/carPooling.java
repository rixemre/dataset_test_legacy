public static boolean carPooling(int[][] trips, int capacity) {
    
    int to_max = 0;
    for (int[] trip : trips) {
        to_max = Math.max(to_max, trip[2]);
    }

    
    int[] diff = new int[to_max + 1];

    
    for (int[] trip : trips) {
        
        diff[trip[1]] += trip[0];
        
        diff[trip[2]] -= trip[0];
    }

    
    int count = 0;

    
    for (int i = 0; i <= to_max; i++) {
        
        count += diff[i];
        
        if (count > capacity) {
            return false;
        }
    }

    
    return true;
}
