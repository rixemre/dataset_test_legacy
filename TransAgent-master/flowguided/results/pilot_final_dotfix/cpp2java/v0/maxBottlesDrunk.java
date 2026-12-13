import java.lang.*;
    static int maxBottlesDrunk(int numBottles, int numExchange) {
        int ans = numBottles; 
        while (numBottles >= numExchange) { 
            ans++; 
            numBottles += 1 - numExchange++;
        }
        return ans;
    }
