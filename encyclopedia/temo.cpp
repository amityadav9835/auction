
#include <iostream>
#include <cstdlib>
#include <ctime>
using namespace std;

void stopAndWait(int n) {
    cout << "\n--- Stop & Wait Protocol ---\n";
    for (int i = 0; i < n; i++) {
        cout << "Sender: Sending Frame " << i << endl;
        int loss = rand() % 4;
        if (loss == 0) {
            cout << "Receiver: Frame " << i << " Lost! Resending...\n";
            i--; // resend same frame
        } else {
            cout << "Receiver: Frame " << i << " Received. Sending ACK.\n";
        }
    }
    cout << "All frames sent successfully using Stop & Wait.\n";
}

void goBackN(int n, int windowSize) {
    cout << "\n--- Go Back N Protocol ---\n";
    int base = 0;
    while (base < n) {
        cout << "Sender: Sending Window [" << base << " to " << min(base + windowSize - 1, n - 1) << "]\n";
        int loss = rand() % 5;
        if (loss == 0) {
            cout << "Receiver: Frame " << base << " Lost! Resending Window...\n";
            continue;  // resend whole window
        }
        cout << "Receiver: All frames in window received successfully.\n";
        base += windowSize;
    }
    cout << "All frames sent successfully using Go-Back-N.\n";
}

void selectiveRepeat(int n, int windowSize) {
    cout << "\n--- Selective Repeat Protocol ---\n";
    int sent[n] = {0};  // 0 - not sent, 1 - sent, 2 - acknowledged
    int ackCount = 0;
    while (ackCount < n) {
        
        for (int i = ackCount; i < ackCount + windowSize && i < n; i++) {
            if (sent[i] == 0) {
                cout << "Sender: Sending Frame " << i << endl;
                sent[i] = 1;
            }
        }

        for (int i = ackCount; i < ackCount + windowSize && i < n; i++) {
            if (sent[i] == 1) {
                int loss = rand() % 5;
                if (loss == 0) {
                    cout << "Receiver: Frame " << i << " Lost! Resend needed.\n";
                    sent[i] = 0;
                } else {
                    cout << "Receiver: Frame " << i << " Received. Sending ACK.\n";
                    sent[i] = 2;
                }
            }
        }

        while (ackCount < n && sent[ackCount] == 2) {
            ackCount++;
        }
    }
    cout << "All frames sent successfully using Selective Repeat.\n";
}

int main() {
    srand(time(0));
    int n, windowSize, choice;

    cout << "Enter number of frames to send: ";
    cin >> n;

    cout << "Enter window size: ";
    cin >> windowSize;

    cout << "\nChoose Protocol:\n";
    cout << "1. Stop & Wait\n2. Go-Back-N\n3. Selective Repeat\n";
    cin >> choice;

    switch (choice) {
        case 1:
            stopAndWait(n);
            break;
        case 2:
            goBackN(n, windowSize);
            break;
        case 3:
            selectiveRepeat(n, windowSize);
            break;
        default:
            cout << "Invalid Choice!\n";
    }

    return 0;
}

