#include "http_server.h"
#include <iostream>
#include <fstream>
#include <sstream>
#include <thread>
#include <chrono>

#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#pragma comment(lib, "ws2_32.lib")
#else
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>
#endif

SimpleHTTPServer::SimpleHTTPServer(int port) : port_(port), running_(false) {}

SimpleHTTPServer::~SimpleHTTPServer() {
    stop();
}

void SimpleHTTPServer::start() {
    running_ = true;
    
#ifdef _WIN32
    WSADATA wsaData;
    WSAStartup(MAKEWORD(2, 2), &wsaData);
#endif
    
    int serverSocket = socket(AF_INET, SOCK_STREAM, 0);
    if (serverSocket < 0) {
        std::cerr << "创建socket失败" << std::endl;
        return;
    }
    
    int opt = 1;
    setsockopt(serverSocket, SOL_SOCKET, SO_REUSEADDR, (char*)&opt, sizeof(opt));
    
    sockaddr_in serverAddr{};
    serverAddr.sin_family = AF_INET;
    serverAddr.sin_addr.s_addr = INADDR_ANY;
    serverAddr.sin_port = htons(port_);
    
    if (bind(serverSocket, (sockaddr*)&serverAddr, sizeof(serverAddr)) < 0) {
        std::cerr << "绑定端口失败" << std::endl;
        return;
    }
    
    listen(serverSocket, 5);
    
    std::cout << "HTTP服务器启动在端口 " << port_ << std::endl;
    std::cout << "访问: http://localhost:" << port_ << std::endl;
    
    while (running_) {
        sockaddr_in clientAddr{};
        socklen_t clientLen = sizeof(clientAddr);
        
        int clientSocket = accept(serverSocket, (sockaddr*)&clientAddr, &clientLen);
        if (clientSocket < 0) continue;
        
        char buffer[4096] = {0};
        recv(clientSocket, buffer, sizeof(buffer), 0);
        
        std::string request(buffer);
        handleRequest(request);
        
        std::string response = "HTTP/1.1 200 OK\r\n";
        response += "Content-Type: text/html\r\n";
        response += "Connection: close\r\n\r\n";
        
        std::string html = "<html><body><h1>RISC-V Simulator API</h1><p>Web interface is ready!</p></body></html>";
        response += html;
        
        send(clientSocket, response.c_str(), response.length(), 0);
        
#ifdef _WIN32
        closesocket(clientSocket);
#else
        close(clientSocket);
#endif
    }
    
#ifdef _WIN32
    closesocket(serverSocket);
    WSACleanup();
#else
    close(serverSocket);
#endif
}

void SimpleHTTPServer::stop() {
    running_ = false;
}

void SimpleHTTPServer::addRoute(const std::string& path, const std::string& method, Handler handler) {
    std::string key = method + " " + path;
    routes_[key] = handler;
}

std::string SimpleHTTPServer::parsePath(const std::string& request) {
    size_t start = request.find(' ');
    if (start == std::string::npos) return "";
    
    size_t end = request.find(' ', start + 1);
    if (end == std::string::npos) return "";
    
    return request.substr(start + 1, end - start - 1);
}

std::string SimpleHTTPServer::parseMethod(const std::string& request) {
    size_t end = request.find(' ');
    if (end == std::string::npos) return "";
    
    return request.substr(0, end);
}

void SimpleHTTPServer::handleRequest(const std::string& request) {
    std::string method = parseMethod(request);
    std::string path = parsePath(request);
    
    std::cout << method << " " << path << std::endl;
}

std::string SimpleHTTPServer::readFile(const std::string& path) {
    std::ifstream file(path, std::ios::binary);
    if (!file) return "";
    
    std::stringstream buffer;
    buffer << file.rdbuf();
    return buffer.str();
}

std::string SimpleHTTPServer::getContentType(const std::string& path) {
    if (path.ends_with(".html")) return "text/html";
    if (path.ends_with(".css")) return "text/css";
    if (path.ends_with(".js")) return "application/javascript";
    if (path.ends_with(".json")) return "application/json";
    return "text/plain";
}

void SimpleHTTPServer::serveStaticFile(const std::string& path, const std::string& filepath) {
    // 简化实现
}

