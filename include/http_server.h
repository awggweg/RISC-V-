#pragma once
#include <string>
#include <functional>
#include <map>
#include <vector>

class SimpleHTTPServer {
public:
    using Handler = std::function<std::string(const std::string&)>;
    
    SimpleHTTPServer(int port = 8080);
    ~SimpleHTTPServer();
    
    void start();
    void stop();
    
    void addRoute(const std::string& path, const std::string& method, Handler handler);
    void serveStaticFile(const std::string& path, const std::string& filepath);
    
private:
    int port_;
    bool running_;
    std::map<std::string, Handler> routes_;
    
    void handleRequest(const std::string& request);
    std::string parsePath(const std::string& request);
    std::string parseMethod(const std::string& request);
    std::string getContentType(const std::string& path);
    std::string readFile(const std::string& path);
};

