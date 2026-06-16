// =================================================
// BUMBLEBEE AUTO-GENERATED PROTOCOL (DO NOT EDIT)
// =================================================
// --- Topic Variables ---
long testTopic = 0;

// --- Speak Control ---
bool speakEnabled = false; // default = quiet

// --- Topic Enum ---
enum Topic {
    TOPIC_UNKNOWN,
    TOPIC_SPEAK_ARDUINOMEGA,
    TOPIC_TEST_TOPIC
};

Topic getTopic(const char* topic) {
    if(strcmp(topic, "speak_arduinomega") == 0) return TOPIC_SPEAK_ARDUINOMEGA;
    if(strcmp(topic, "test_topic") == 0) return TOPIC_TEST_TOPIC;
    return TOPIC_UNKNOWN;
}

void executeTopic(Topic topic, const char* value_str) {
    switch(topic) {
        case TOPIC_SPEAK_ARDUINOMEGA:
            if(atol(value_str) == 11) speakEnabled = true;
            if(atol(value_str) == 0) speakEnabled = false;
            break;
        case TOPIC_TEST_TOPIC:
            testTopic = atol(value_str);
            break;
        default:
            break;
    }
}

// --- Core Routing ---
void publish(const char* topic, long value) {
    if(!speakEnabled) return;
    Serial.print(topic);
    Serial.print(" ");
    Serial.println(value);
}
void publish(const char* topic, float value) {
    if(!speakEnabled) return;
    Serial.print(topic);
    Serial.print(" ");
    Serial.println(value, 4); // 4 decimal places
}
void publish(const char* topic, const char* value) {
    if(!speakEnabled) return;
    Serial.print(topic);
    Serial.print(" ");
    Serial.println(value);
}

void processLine(const char* line) {
    char topicStr[32];
    char valueStr[64];
    
    // Split by first space
    const char* spacePos = strchr(line, ' ');
    if (spacePos != NULL) {
        size_t topicLen = spacePos - line;
        if (topicLen < sizeof(topicStr)) {
            strncpy(topicStr, line, topicLen);
            topicStr[topicLen] = '\0';
            strncpy(valueStr, spacePos + 1, sizeof(valueStr) - 1);
            valueStr[sizeof(valueStr) - 1] = '\0';
            
            Topic t = getTopic(topicStr);
            if (t != TOPIC_UNKNOWN) {
                executeTopic(t, valueStr);
            }
        }
    }
}

void readSerial() {
    static char rxBuffer[128];
    static uint8_t rxIndex = 0;
    while (Serial.available() > 0) {
        char c = Serial.read();
        if (c == '\n' || c == '\r') {
            if (rxIndex > 0) {
                rxBuffer[rxIndex] = '\0';
                processLine(rxBuffer);
                rxIndex = 0;
            }
        } else {
            if (rxIndex < sizeof(rxBuffer) - 1) {
                rxBuffer[rxIndex++] = c;
            }
        }
    }
}
// =================================================
// END AUTO-GENERATED PROTOCOL
// =================================================


void setup() {
}
void loop() {
}
