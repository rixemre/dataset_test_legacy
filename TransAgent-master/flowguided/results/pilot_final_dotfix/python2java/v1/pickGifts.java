import java.util.PriorityQueue;
import java.lang.Math;
    public static int pickGifts(int[] gifts, int k) {
        
        PriorityQueue<Integer> q = new PriorityQueue<>();
        for (int gift : gifts) {
            q.add(-gift);
        }

        
        while (k > 0) {
            
            int x = q.poll();
            q.add(-(int)Math.sqrt(-x));
            k--;
        }

        
        int sum = 0;
        while (!q.isEmpty()) {
            sum += q.poll();
        }

        
        return -sum;
    }
