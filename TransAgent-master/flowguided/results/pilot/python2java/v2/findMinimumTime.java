import java.util.*;
    static int findMinimumTime(int[][] tasks) {
        
        Arrays.sort(tasks, Comparator.comparingInt(task -> task[1]));
        boolean[] run = new boolean[tasks[tasks.length - 1][1] + 1];
        int res = 0;
        
        for (int[] task : tasks) {
            int start = task[0], end = task[1], duration = task[2];
            
            duration -= Arrays.stream(run, start, end + 1).sum();
            res += Math.max(duration, 0);
            
            for (int j = end; j >= 0; j--) {
                
                if (duration <= 0) {
                    break;
                }
                
                if (!run[j]) {
                    
                    run[j] = true;
                    duration--;
                }
            }
        }
        return res;
    }
