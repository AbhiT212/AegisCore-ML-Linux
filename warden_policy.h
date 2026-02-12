static int should_kill(int cpu, int ram) {
    if (cpu <= 25) {
        return 0;
    } else {
        if (ram <= 868) {
            if (ram <= 53) {
                return 1;
            } else {
                if (ram <= 790) {
                    if (ram <= 670) {
                        return 0;
                    } else {
                        return 0;
                    }
                } else {
                    if (ram <= 811) {
                        return 1;
                    } else {
                        return 0;
                    }
                }
            }
        } else {
            if (cpu <= 28) {
                if (cpu <= 25) {
                    return 1;
                } else {
                    return 0;
                }
            } else {
                return 1;
            }
        }
    }
    return 0;
}