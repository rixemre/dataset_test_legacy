import java.util.ArrayList;
import java.util.Collections;
    static int countTestedDevices(ArrayList<Integer> batteryPercentages) {
        
        int n = batteryPercentages.size();
        int need = 0;

        
        for (int i = 0; i < n; i++) {
            
            if (batteryPercentages.get(i) > 0) {
                
                need++;

                
                for (int j = i + 1; j < n; j++) {
                    
                    int newValue = Math.max(batteryPercentages.get(j) - 1, 0);
                    batteryPercentages.set(j, newValue);
                }
            }
        }

        
        return need;
    }
